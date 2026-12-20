import uuid

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from apps.reservations.models import Reservation

from .models import Payment
from .services import (
    EsewaConfigurationError,
    EsewaVerificationError,
    build_signed_payload,
    verify_callback_payload,
    verify_transaction_with_gateway,
)


@login_required
def initiate_reservation_payment(request, reservation_id):
    reservation = get_object_or_404(
        Reservation.objects.select_related('property'),
        pk=reservation_id,
        customer=request.user,
    )
    if reservation.status not in [
        Reservation.Status.PENDING,
        Reservation.Status.AWAITING_PAYMENT,
    ]:
        messages.warning(request, 'This reservation does not require a new payment.')
        return redirect('reservations:detail', pk=reservation.pk)

    existing = Payment.objects.filter(
        payer=request.user,
        purpose=Payment.Purpose.RESERVATION,
        status__in=[Payment.Status.PENDING, Payment.Status.PAYMENT_VERIFICATION],
        transaction_uuid__contains=f"-reservation-{reservation.pk}-",
    ).first()
    if existing:
        payment = existing
    else:
        transaction_uuid = f"estate-reservation-{reservation.pk}-{uuid.uuid4().hex[:12]}"
        payment = Payment.objects.create(
            payer=request.user,
            purpose=Payment.Purpose.RESERVATION,
            method=request.POST.get('method', Payment.Method.ESEWA),
            status=(
                Payment.Status.PAYMENT_VERIFICATION
                if request.POST.get('method') == Payment.Method.OFFLINE
                else Payment.Status.PENDING
            ),
            amount=reservation.property.price,
            transaction_uuid=transaction_uuid,
        )

    method = request.POST.get('method', payment.method)
    if method == Payment.Method.OFFLINE:
        payment.method = Payment.Method.OFFLINE
        payment.status = Payment.Status.PAYMENT_VERIFICATION
        if request.FILES.get('receipt'):
            payment.receipt = request.FILES['receipt']
        payment.offline_reference = request.POST.get('offline_reference', '').strip()
        payment.save()
        reservation.status = Reservation.Status.PAYMENT_VERIFICATION
        reservation.save(update_fields=['status', 'updated_at'])
        messages.success(request, 'Offline payment submitted for administrator verification.')
        return redirect('reservations:detail', pk=reservation.pk)

    try:
        payload = build_signed_payload(
            amount=payment.amount,
            transaction_uuid=payment.transaction_uuid,
            product_code=settings.ESEWA_PRODUCT_CODE,
        )
    except EsewaConfigurationError as exc:
        messages.error(request, str(exc))
        return redirect('reservations:detail', pk=reservation.pk)

    payload.update({
        'success_url': request.build_absolute_uri(
            f"/payments/esewa/success/?reservation={reservation.pk}"
        ),
        'failure_url': request.build_absolute_uri(
            f"/payments/esewa/failure/?reservation={reservation.pk}"
        ),
    })
    return render(
        request,
        'payments/esewa_redirect.html',
        {'payment': payment, 'payload': payload, 'form_url': settings.ESEWA_FORM_URL},
    )


@login_required
def esewa_success(request):
    reservation_id = request.GET.get('reservation')
    reservation = get_object_or_404(
        Reservation,
        pk=reservation_id,
        customer=request.user,
    )
    encoded_data = request.GET.get('data')
    try:
        callback = verify_callback_payload(encoded_data)
        payment = get_object_or_404(
            Payment,
            transaction_uuid=callback.get('transaction_uuid'),
            payer=request.user,
            purpose=Payment.Purpose.RESERVATION,
        )
        if abs(float(payment.amount) - float(callback.get('total_amount', '0'))) > 0.001:
            raise EsewaVerificationError('The paid amount does not match the reservation payment.')
        if callback.get('product_code') != settings.ESEWA_PRODUCT_CODE:
            raise EsewaVerificationError('The eSewa product code does not match this merchant.')

        gateway = verify_transaction_with_gateway(
            product_code=settings.ESEWA_PRODUCT_CODE,
            total_amount=payment.amount,
            transaction_uuid=payment.transaction_uuid,
        )
        with transaction.atomic():
            payment.status = Payment.Status.COMPLETED
            payment.gateway_transaction_code = gateway.get('ref_id', '')
            payment.gateway_reference = callback.get('transaction_code', '')
            payment.verified_at = timezone.now()
            payment.save(update_fields=[
                'status',
                'gateway_transaction_code',
                'gateway_reference',
                'verified_at',
                'updated_at',
            ])
            reservation.status = Reservation.Status.CONFIRMED
            reservation.confirmed_at = timezone.now()
            reservation.save(update_fields=['status', 'confirmed_at', 'updated_at'])
            reservation.property.availability = reservation.property.Availability.RESERVED
            reservation.property.save(update_fields=['availability', 'updated_at'])
    except (EsewaVerificationError, Payment.DoesNotExist):
        messages.error(request, 'eSewa payment could not be verified. No reservation was confirmed.')
        return redirect('reservations:detail', pk=reservation.pk)
    messages.success(request, 'eSewa payment verified and reservation confirmed.')
    return redirect('reservations:detail', pk=reservation.pk)


@login_required
def esewa_failure(request):
    reservation_id = request.GET.get('reservation')
    reservation = get_object_or_404(Reservation, pk=reservation_id, customer=request.user)
    Payment.objects.filter(
        payer=request.user,
        purpose=Payment.Purpose.RESERVATION,
        transaction_uuid__contains=f"-reservation-{reservation.pk}-",
    ).update(status=Payment.Status.FAILED)
    messages.error(request, 'eSewa payment was cancelled or failed.')
    return redirect('reservations:detail', pk=reservation.pk)
