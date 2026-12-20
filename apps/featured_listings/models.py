from django.db import models

from apps.accounts.models import User
from apps.properties.models import Property


class FeaturedListingRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending Payment'
        PAYMENT_VERIFICATION = 'payment_verification', 'Payment Verification'
        APPROVED = 'approved', 'Approved'
        REJECTED = 'rejected', 'Rejected'
        CANCELLED = 'cancelled', 'Cancelled'

    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='featured_requests')
    requester = models.ForeignKey(User, on_delete=models.CASCADE, related_name='featured_requests')
    status = models.CharField(max_length=25, choices=Status.choices, default=Status.PENDING)
    duration_days = models.PositiveSmallIntegerField(default=30)
    starts_at = models.DateTimeField(null=True, blank=True)
    ends_at = models.DateTimeField(null=True, blank=True)
    reviewed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_featured_requests',
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    remarks = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

# Create your models here.
