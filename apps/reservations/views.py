from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from apps.accounts.models import User
from apps.payments.models import Payment
from apps.properties.models import Property

from .forms import ReservationForm
from .models import Reservation


@login_required
def create_reservation(request, public_id):
    if request.user.role != User.Role.CUSTOMER:
        messages.error(request, 'Only customers can reserve properties.')
        return redirect('dashboards:index')
    property = get_object_or_404(
        Property,
        public_id=public_id,
        approval_status=Property.ApprovalStatus.APPROVED,
        availability=Property.Availability.AVAILABLE,
    )
    form = ReservationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        exists = Reservation.objects.filter(
            customer=request.user,
            property=property,
            status__in=[
                Reservation.Status.PENDING,
                Reservation.Status.AWAITING_PAYMENT,
                Reservation.Status.PAYMENT_VERIFICATION,
                Reservation.Status.CONFIRMED,
            ],
        ).exists()
        if exists:
            messages.warning(request, 'You already have an active reservation for this property.')
            return redirect('reservations:list')
        reservation = form.save(commit=False)
        reservation.customer = request.user
        reservation.property = property
        reservation.status = Reservation.Status.AWAITING_PAYMENT
        reservation.save()
        messages.success(request, 'Reservation created. Select a payment method to continue.')
        return redirect('reservations:detail', pk=reservation.pk)
    return render(request, 'reservations/create.html', {'property': property, 'form': form})


@login_required
def reservation_list(request):
    reservations = Reservation.objects.filter(customer=request.user).select_related('property')
    return render(request, 'reservations/list.html', {'reservations': reservations})


@login_required
def reservation_detail(request, pk):
    reservation = get_object_or_404(
        Reservation.objects.select_related('property'),
        pk=pk,
        customer=request.user,
    )
    payment = Payment.objects.filter(
        payer=request.user,
        purpose=Payment.Purpose.RESERVATION,
        transaction_uuid__contains=f"-reservation-{reservation.pk}-",
    ).first()
    return render(request, 'reservations/detail.html', {'reservation': reservation, 'payment': payment})
