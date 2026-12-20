from django.db import models

from apps.accounts.models import User


class RecommendationPreference(models.Model):
    customer = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='recommendation_preference',
    )
    preferred_district = models.CharField(max_length=100, blank=True)
    preferred_property_type = models.CharField(max_length=20, blank=True)
    preferred_listing_type = models.CharField(max_length=10, blank=True)
    min_price = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)
    max_price = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)
    min_land_area = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    bedrooms = models.PositiveSmallIntegerField(null=True, blank=True)
    parking_required = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

# Create your models here.
