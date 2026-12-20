from django.conf import settings
from django.test import TestCase
from django.urls import reverse

from .models import User


class RoleAndRegistrationTests(TestCase):
    def test_customer_registration_creates_customer_profile(self):
        response = self.client.post(reverse('accounts:register'), {
            'username': 'customer1',
            'email': 'customer1@example.com',
            'first_name': 'Test',
            'last_name': 'Customer',
            'role': 'customer',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        })
        self.assertEqual(response.status_code, 302)
        user = User.objects.get(username='customer1')
        self.assertTrue(hasattr(user, 'profile'))
        self.assertEqual(user.role, User.Role.CUSTOMER)

    def test_customer_cannot_open_admin_dashboard(self):
        user = User.objects.create_user(
            username='customer',
            password='StrongPass123!',
            role=User.Role.CUSTOMER,
        )
        self.client.force_login(user)
        response = self.client.get(reverse('dashboards:admin'))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response['Location'], settings.ADMIN_SITE_URL)

    def test_administrator_login_opens_admin_dashboard(self):
        User.objects.create_user(
            username='administrator',
            password='StrongPass123!',
            role=User.Role.ADMIN,
        )
        response = self.client.post(reverse('accounts:login'), {
            'username': 'administrator',
            'password': 'StrongPass123!',
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response['Location'], settings.ADMIN_SITE_URL)
        self.assertNotIn('_auth_user_id', response.wsgi_request.session)
