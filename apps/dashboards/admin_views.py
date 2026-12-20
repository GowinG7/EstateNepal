from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from apps.accounts.models import User
from apps.payments.models import Payment
from apps.properties.models import Property
from apps.reservations.models import Reservation


def _require_administrator(request):
    if not request.user.is_administrator:
        raise PermissionDenied


@login_required
def admin_dashboard(request):
    _require_administrator(request)
    stats = {
        'customers': User.objects.filter(role=User.Role.CUSTOMER).count(),
        'partners': User.objects.filter(role__in=[User.Role.OWNER, User.Role.AGENT]).count(),
        'properties': Property.objects.count(),
        'pending': Property.objects.filter(approval_status=Property.ApprovalStatus.PENDING).count(),
        'approved': Property.objects.filter(approval_status=Property.ApprovalStatus.APPROVED).count(),
        'rejected': Property.objects.filter(approval_status=Property.ApprovalStatus.REJECTED).count(),
        'payments_pending': Payment.objects.filter(status=Payment.Status.PAYMENT_VERIFICATION).count(),
    }
    pending_properties = Property.objects.filter(
        approval_status=Property.ApprovalStatus.PENDING
    ).select_related('owner').prefetch_related('documents', 'images')[:30]
    return render(
        request,
        'admin/dashboard.html',
        {
            'stats': stats,
            'pending_properties': pending_properties,
            'pending_payments': Payment.objects.filter(
                status=Payment.Status.PAYMENT_VERIFICATION
            ).select_related('payer', 'verified_by')[:30],
        },
    )


@login_required
@require_POST
def review_property(request, public_id):
    _require_administrator(request)
    property = Property.objects.filter(public_id=public_id).first()
    if not property:
        messages.error(request, 'Property not found.')
        return redirect('dashboards:admin')

    decision = request.POST.get('decision')
    if decision == 'approve':
        property.approval_status = Property.ApprovalStatus.APPROVED
        property.rejection_reason = ''
    elif decision == 'reject':
        reason = request.POST.get('reason', '').strip()
        if not reason:
            messages.error(request, 'A rejection reason is required.')
            return redirect('dashboards:admin')
        property.approval_status = Property.ApprovalStatus.REJECTED
        property.rejection_reason = reason
    else:
        messages.error(request, 'Invalid review decision.')
        return redirect('dashboards:admin')

    property.reviewed_by = request.user
    property.reviewed_at = timezone.now()
    property.save(update_fields=[
        'approval_status', 'rejection_reason', 'reviewed_by', 'reviewed_at', 'updated_at'
    ])
    messages.success(request, f"Property {decision} successfully.")
    return redirect('dashboards:admin')


@login_required
@require_POST
def verify_payment(request, payment_id):
    _require_administrator(request)
    payment = Payment.objects.filter(pk=payment_id).first()
    if not payment:
        messages.error(request, 'Payment record not found.')
        return redirect('dashboards:admin')

    decision = request.POST.get('decision')
    remarks = request.POST.get('remarks', '').strip()
    if decision == 'approve':
        payment.status = Payment.Status.COMPLETED
        if payment.purpose == Payment.Purpose.RESERVATION:
            try:
                reservation_id = int(payment.transaction_uuid.split('-reservation-', 1)[1].split('-', 1)[0])
            except (IndexError, ValueError):
                reservation_id = None
            reservation = Reservation.objects.filter(
                pk=reservation_id,
                customer=payment.payer,
                status=Reservation.Status.PAYMENT_VERIFICATION,
            ).select_related('property').first()
            if reservation:
                reservation.status = Reservation.Status.CONFIRMED
                reservation.confirmed_at = timezone.now()
                reservation.save(update_fields=['status', 'confirmed_at', 'updated_at'])
                reservation.property.availability = reservation.property.Availability.RESERVED
                reservation.property.save(update_fields=['availability', 'updated_at'])
    elif decision == 'reject':
        if not remarks:
            messages.error(request, 'Verification remarks are required when rejecting a payment.')
            return redirect('dashboards:admin')
        payment.status = Payment.Status.REJECTED
    else:
        messages.error(request, 'Invalid payment decision.')
        return redirect('dashboards:admin')

    payment.verification_remarks = remarks
    payment.verified_by = request.user
    payment.verified_at = timezone.now()
    payment.save(update_fields=[
        'status',
        'verification_remarks',
        'verified_by',
        'verified_at',
        'updated_at',
    ])
    messages.success(request, f"Offline payment {decision} successfully.")
    return redirect('dashboards:admin')
