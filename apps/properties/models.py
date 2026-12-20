import os
import uuid

from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
from django.core.validators import MaxValueValidator, MinValueValidator

from apps.accounts.models import User


def validate_property_image(file):
    allowed = {'.jpg', '.jpeg', '.png', '.webp'}
    extension = os.path.splitext(file.name)[1].lower()
    if extension not in allowed:
        raise ValidationError('Only JPG, JPEG, PNG, and WebP images are allowed.')
    if file.size > 5 * 1024 * 1024:
        raise ValidationError('Each property image must be 5 MB or smaller.')


def validate_property_document(file):
    allowed = {'.pdf', '.jpg', '.jpeg', '.png'}
    extension = os.path.splitext(file.name)[1].lower()
    if extension not in allowed:
        raise ValidationError('Supporting documents must be PDF, JPG, JPEG, or PNG.')
    if file.size > 10 * 1024 * 1024:
        raise ValidationError('Each supporting document must be 10 MB or smaller.')


class PropertyAmenity(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Property(models.Model):
    class ApprovalStatus(models.TextChoices):
        PENDING = 'pending', 'Pending Review'
        APPROVED = 'approved', 'Approved'
        REJECTED = 'rejected', 'Rejected'

    class ListingType(models.TextChoices):
        SALE = 'sale', 'For Sale'
        RENT = 'rent', 'For Rent'

    class PropertyType(models.TextChoices):
        HOUSE = 'house', 'House'
        LAND = 'land', 'Land'
        APARTMENT = 'apartment', 'Apartment'
        COMMERCIAL = 'commercial', 'Commercial'
        ROOM = 'room', 'Room'

    class Availability(models.TextChoices):
        AVAILABLE = 'available', 'Available'
        RESERVED = 'reserved', 'Reserved'
        SOLD = 'sold', 'Sold'
        RENTED = 'rented', 'Rented'
        UNAVAILABLE = 'unavailable', 'Unavailable'

    owner = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='properties',
        limit_choices_to=Q(role__in=[User.Role.OWNER, User.Role.AGENT]),
    )
    public_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    title = models.CharField(max_length=180)
    description = models.TextField()
    property_type = models.CharField(max_length=20, choices=PropertyType.choices)
    listing_type = models.CharField(max_length=10, choices=ListingType.choices)
    price = models.DecimalField(max_digits=14, decimal_places=2)
    location = models.CharField(max_length=255)
    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        validators=[MinValueValidator(-90), MaxValueValidator(90)],
    )
    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        validators=[MinValueValidator(-180), MaxValueValidator(180)],
    )
    district = models.CharField(max_length=100)
    municipality = models.CharField(max_length=100)
    ward = models.PositiveSmallIntegerField()
    land_area = models.DecimalField(max_digits=12, decimal_places=2, help_text='Square feet')
    building_area = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    bedrooms = models.PositiveSmallIntegerField(default=0)
    bathrooms = models.PositiveSmallIntegerField(default=0)
    parking = models.BooleanField(default=False)
    amenities = models.ManyToManyField(PropertyAmenity, blank=True)
    condition = models.CharField(max_length=100, blank=True)
    availability = models.CharField(
        max_length=20,
        choices=Availability.choices,
        default=Availability.AVAILABLE,
        db_index=True,
    )
    approval_status = models.CharField(
        max_length=20,
        choices=ApprovalStatus.choices,
        default=ApprovalStatus.PENDING,
        db_index=True,
    )
    rejection_reason = models.TextField(blank=True)
    is_featured = models.BooleanField(default=False, db_index=True)
    reviewed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_properties',
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['approval_status', 'availability', '-created_at']),
            models.Index(fields=['district', 'municipality', 'property_type']),
            models.Index(fields=['listing_type', 'price']),
        ]

    @property
    def is_publicly_visible(self):
        return (
            self.approval_status == self.ApprovalStatus.APPROVED
            and self.availability == self.Availability.AVAILABLE
        )

    def clean(self):
        if (self.latitude is None) != (self.longitude is None):
            raise ValidationError('Enter both latitude and longitude, or leave both blank.')
        if self.price is not None and self.price < 0:
            raise ValidationError({'price': 'Price cannot be negative.'})
        if self.ward is not None and not 1 <= self.ward <= 32:
            raise ValidationError({'ward': 'Ward must be between 1 and 32.'})

    def __str__(self):
        return self.title


class PropertyImage(models.Model):
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='properties/images/', validators=[validate_property_image])
    alt_text = models.CharField(max_length=180, blank=True)
    is_primary = models.BooleanField(default=False)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-is_primary', 'uploaded_at']
        constraints = [
            models.UniqueConstraint(
                fields=['property'],
                condition=Q(is_primary=True),
                name='one_primary_image_per_property',
            )
        ]


class PropertyDocument(models.Model):
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='documents')
    title = models.CharField(max_length=180)
    document = models.FileField(upload_to='properties/documents/', validators=[validate_property_document])
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class Favorite(models.Model):
    customer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='favorites',
    )
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='favorited_by')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['customer', 'property'], name='unique_customer_property_favorite'),
        ]
        ordering = ['-created_at']


class PropertyComparison(models.Model):
    customer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comparisons')
    properties = models.ManyToManyField(Property, related_name='comparison_sets')
    name = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

# Create your models here.
