from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import User
from .models import Property


class PropertyVisibilityAndOwnershipTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            username='owner1',
            password='StrongPass123!',
            role=User.Role.OWNER,
        )
        self.other_owner = User.objects.create_user(
            username='owner2',
            password='StrongPass123!',
            role=User.Role.OWNER,
        )
        self.property = Property.objects.create(
            owner=self.owner,
            title='Test House',
            description='A test property',
            property_type=Property.PropertyType.HOUSE,
            listing_type=Property.ListingType.SALE,
            price=5000000,
            location='Test Location',
            district='Kathmandu',
            municipality='Kathmandu',
            ward=10,
            land_area=1000,
            building_area=1200,
            bedrooms=3,
            bathrooms=2,
            approval_status=Property.ApprovalStatus.PENDING,
        )

    def test_pending_property_not_visible_in_public_search(self):
        response = self.client.get(reverse('properties:list'))
        self.assertNotContains(response, 'Test House')

    def test_owner_cannot_edit_another_owner_property(self):
        self.client.force_login(self.other_owner)
        response = self.client.get(
            reverse('properties:edit', args=[self.property.public_id])
        )
        self.assertEqual(response.status_code, 404)

    def test_coordinate_search_filters_by_radius_and_shows_distance(self):
        nearby = Property.objects.create(
            owner=self.owner,
            title='Nearby House',
            description='Close to search point',
            property_type=Property.PropertyType.HOUSE,
            listing_type=Property.ListingType.SALE,
            price=5000000,
            location='Kathmandu',
            latitude=27.7200,
            longitude=85.3240,
            district='Kathmandu',
            municipality='Kathmandu',
            ward=10,
            land_area=1000,
            approval_status=Property.ApprovalStatus.APPROVED,
        )
        Property.objects.create(
            owner=self.owner,
            title='Far House',
            description='Outside search radius',
            property_type=Property.PropertyType.HOUSE,
            listing_type=Property.ListingType.SALE,
            price=5000000,
            location='Pokhara',
            latitude=28.2096,
            longitude=83.9856,
            district='Kaski',
            municipality='Pokhara',
            ward=10,
            land_area=1000,
            approval_status=Property.ApprovalStatus.APPROVED,
        )

        response = self.client.get(reverse('properties:list'), {
            'latitude': '27.7172',
            'longitude': '85.3240',
            'radius_km': '2',
        })

        self.assertContains(response, 'Nearby House')
        self.assertNotContains(response, 'Far House')
        self.assertContains(response, 'km away')
        self.assertEqual(response.context['properties'][0].pk, nearby.pk)

    def test_invalid_coordinate_pair_displays_error(self):
        response = self.client.get(reverse('properties:list'), {'latitude': '27.7'})

        self.assertContains(response, 'Enter valid coordinates')
