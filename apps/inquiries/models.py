from django.db import models
from django.db.models import Q

from apps.accounts.models import User
from apps.properties.models import Property


class Inquiry(models.Model):
    class Status(models.TextChoices):
        OPEN = 'open', 'Open'
        RESPONDED = 'responded', 'Responded'
        CLOSED = 'closed', 'Closed'

    customer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='inquiries')
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='inquiries')
    message = models.TextField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.OPEN)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [models.Index(fields=['status', '-created_at'])]


class InquiryResponse(models.Model):
    inquiry = models.OneToOneField(Inquiry, on_delete=models.CASCADE, related_name='response')
    responder = models.ForeignKey(User, on_delete=models.CASCADE, related_name='inquiry_responses')
    response = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)


class ViewingRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        APPROVED = 'approved', 'Approved'
        RESCHEDULED = 'rescheduled', 'Rescheduled'
        COMPLETED = 'completed', 'Completed'
        CANCELLED = 'cancelled', 'Cancelled'
        REJECTED = 'rejected', 'Rejected'

    customer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='viewing_requests')
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='viewing_requests')
    requested_date = models.DateField()
    requested_time = models.TimeField()
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['requested_date', 'requested_time']
        constraints = [
            models.UniqueConstraint(
                fields=['customer', 'property', 'requested_date', 'requested_time'],
                name='unique_customer_property_viewing_slot',
            )
        ]

# Create your models here.
