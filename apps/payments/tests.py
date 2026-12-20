from django.test import SimpleTestCase
from django.test.utils import override_settings

from .services import build_signed_payload


class EsewaSignatureTests(SimpleTestCase):
    @override_settings(ESEWA_SECRET_KEY='test-secret')
    def test_signed_payload_contains_required_fields(self):
        payload = build_signed_payload(
            amount=1000,
            transaction_uuid='estate-test-uuid',
            product_code='EPAYTEST',
        )
        self.assertEqual(payload['signed_field_names'], 'total_amount,transaction_uuid,product_code')
        self.assertEqual(payload['total_amount'], '1000.00')
        self.assertTrue(payload['signature'])
