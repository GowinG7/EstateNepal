from django.db import models

from apps.accounts.models import User


class Payment(models.Model):
    class Purpose(models.TextChoices):
        RESERVATION = 'reservation', 'Property Reservation'
        FEATURED = 'featured', 'Featured Listing Promotion'

    class Method(models.TextChoices):
        ESEWA = 'esewa', 'eSewa'
        OFFLINE = 'offline', 'Offline'

    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        PAYMENT_VERIFICATION = 'payment_verification', 'Payment Verification'
        COMPLETED = 'completed', 'Completed'
        FAILED = 'failed', 'Failed'
        CANCELLED = 'cancelled', 'Cancelled'
        REJECTED = 'rejected', 'Rejected'
        REFUNDED = 'refunded', 'Refunded'

    payer = models.ForeignKey(User, on_delete=models.PROTECT, related_name='payments')
    purpose = models.CharField(max_length=20, choices=Purpose.choices)
    method = models.CharField(max_length=20, choices=Method.choices)
    status = models.CharField(max_length=25, choices=Status.choices, default=Status.PENDING)
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    transaction_uuid = models.CharField(max_length=100, unique=True)
    gateway_transaction_code = models.CharField(max_length=100, blank=True)
    gateway_reference = models.CharField(max_length=100, blank=True)
    offline_reference = models.CharField(max_length=100, blank=True)
    receipt = models.FileField(upload_to='payments/receipts/', blank=True, null=True)
    verification_remarks = models.TextField(blank=True)
    verified_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='verified_payments',
    )
    verified_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [models.Index(fields=['purpose', 'status', '-created_at'])]

# Create your models here.
