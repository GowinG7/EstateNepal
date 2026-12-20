from django.db import models
from django.db.models import Q

from apps.accounts.models import User
from apps.properties.models import Property


class Reservation(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        AWAITING_PAYMENT = 'awaiting_payment', 'Awaiting Payment'
        PAYMENT_VERIFICATION = 'payment_verification', 'Payment Verification'
        CONFIRMED = 'confirmed', 'Confirmed'
        REJECTED = 'rejected', 'Rejected'
        CANCELLED = 'cancelled', 'Cancelled'

    customer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reservations')
    property = models.ForeignKey(Property, on_delete=models.PROTECT, related_name='reservations')
    status = models.CharField(max_length=25, choices=Status.choices, default=Status.PENDING)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['customer', 'property'],
                condition=Q(status__in=[
                    'pending',
                    'awaiting_payment',
                    'payment_verification',
                    'confirmed',
                ]),
                name='unique_active_reservation_per_customer_property',
            )
        ]

# Create your models here.
