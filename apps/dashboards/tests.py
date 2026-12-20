from django.test import TestCase, override_settings
from django.urls import reverse

from admin_portal.settings import TEMPLATES as ADMIN_TEMPLATES
from apps.accounts.models import User
from apps.properties.models import Property


class DashboardPresentationTests(TestCase):
    @override_settings(ROOT_URLCONF='admin_portal.urls', TEMPLATES=ADMIN_TEMPLATES)
    def test_administrator_dashboard_uses_a_separate_admin_shell(self):
        administrator = User.objects.create_user(
            username='dashboard-admin',
            password='StrongPass123!',
            role=User.Role.ADMIN,
        )
        self.client.force_login(administrator)

        response = self.client.get(reverse('dashboards:admin'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'admin/base.html')
        self.assertTemplateUsed(response, 'admin/dashboard.html')
        self.assertContains(response, 'Listing review')
        self.assertContains(response, 'Payment verification')
        self.assertContains(response, 'Visit public site')
        self.assertNotContains(response, 'Price Estimate')

    def test_public_homepage_keeps_the_marketplace_navigation(self):
        response = self.client.get(reverse('dashboards:index'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'base.html')
        self.assertContains(response, 'Price Estimate')
        self.assertNotContains(response, 'Admin console')

    @override_settings(ROOT_URLCONF='admin_portal.urls', TEMPLATES=ADMIN_TEMPLATES)
    def test_non_administrator_is_forbidden_from_admin_portal(self):
        customer = User.objects.create_user(
            username='portal-customer',
            password='StrongPass123!',
            role=User.Role.CUSTOMER,
        )
        self.client.force_login(customer)

        response = self.client.get(reverse('dashboards:admin'))

        self.assertEqual(response.status_code, 403)

    @override_settings(ROOT_URLCONF='admin_portal.urls', TEMPLATES=ADMIN_TEMPLATES)
    def test_admin_portal_login_rejects_non_administrator_account(self):
        customer = User.objects.create_user(
            username='login-customer',
            password='StrongPass123!',
            role=User.Role.CUSTOMER,
        )

        response = self.client.post(reverse('accounts:login'), {
            'username': customer.username,
            'password': 'StrongPass123!',
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'This account does not have administrator access.')

    @override_settings(ROOT_URLCONF='admin_portal.urls', TEMPLATES=ADMIN_TEMPLATES)
    def test_admin_portal_login_accepts_administrator_account(self):
        administrator = User.objects.create_user(
            username='login-admin',
            password='StrongPass123!',
            role=User.Role.ADMIN,
        )

        response = self.client.post(reverse('accounts:login'), {
            'username': administrator.username,
            'password': 'StrongPass123!',
        })

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response['Location'], reverse('dashboards:admin'))
        self.assertEqual(response.wsgi_request.session['_auth_user_id'], str(administrator.pk))

    @override_settings(ROOT_URLCONF='admin_portal.urls', TEMPLATES=ADMIN_TEMPLATES)
    def test_administrator_profile_uses_admin_templates(self):
        administrator = User.objects.create_user(
            username='profile-admin',
            password='StrongPass123!',
            role=User.Role.ADMIN,
        )
        self.client.force_login(administrator)

        response = self.client.get(reverse('accounts:profile'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'admin/profile.html')
        self.assertTemplateUsed(response, 'admin/base.html')

    @override_settings(ROOT_URLCONF='admin_portal.urls', TEMPLATES=ADMIN_TEMPLATES)
    def test_administrator_can_review_a_pending_listing(self):
        administrator = User.objects.create_user(
            username='review-admin',
            password='StrongPass123!',
            role=User.Role.ADMIN,
        )
        owner = User.objects.create_user(
            username='review-owner',
            password='StrongPass123!',
            role=User.Role.OWNER,
        )
        property = Property.objects.create(
            owner=owner,
            title='Reviewable house',
            description='A listing awaiting review.',
            property_type=Property.PropertyType.HOUSE,
            listing_type=Property.ListingType.SALE,
            price=5000000,
            location='Kathmandu',
            district='Kathmandu',
            municipality='Kathmandu',
            ward=1,
            land_area=1000,
        )
        self.client.force_login(administrator)

        response = self.client.post(
            reverse('dashboards:review_property', args=[property.public_id]),
            {'decision': 'approve'},
        )

        property.refresh_from_db()
        self.assertEqual(response.status_code, 302)
        self.assertEqual(property.approval_status, Property.ApprovalStatus.APPROVED)
        self.assertEqual(property.reviewed_by, administrator)
