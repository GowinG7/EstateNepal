import base64
import hashlib
import hmac
import json
from urllib.parse import urlencode
from urllib.request import urlopen

from django.conf import settings


class EsewaConfigurationError(Exception):
    pass


class EsewaVerificationError(Exception):
    pass


def _secret_key():
    secret = getattr(settings, 'ESEWA_SECRET_KEY', '')
    if not secret:
        raise EsewaConfigurationError(
            'ESEWA_SECRET_KEY is not configured. Set the official sandbox/merchant secret in environment variables.'
        )
    return secret


def build_signed_payload(*, amount, transaction_uuid, product_code):
    total_amount = f"{amount:.2f}"
    signed_data = (
        f"total_amount={total_amount},"
        f"transaction_uuid={transaction_uuid},"
        f"product_code={product_code}"
    )
    signature = base64.b64encode(
        hmac.new(
            _secret_key().encode('utf-8'),
            signed_data.encode('utf-8'),
            hashlib.sha256,
        ).digest()
    ).decode('utf-8')
    return {
        'amount': total_amount,
        'tax_amount': '0',
        'total_amount': total_amount,
        'transaction_uuid': transaction_uuid,
        'product_service_charge': '0',
        'product_delivery_charge': '0',
        'product_code': product_code,
        'signed_field_names': 'total_amount,transaction_uuid,product_code',
        'signature': signature,
    }


def verify_callback_payload(encoded_data):
    if not encoded_data:
        raise EsewaVerificationError('Missing eSewa callback data.')
    try:
        decoded = base64.b64decode(encoded_data).decode('utf-8')
        payload = json.loads(decoded)
    except (ValueError, json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise EsewaVerificationError('Invalid eSewa callback response.') from exc

    signed_field_names = payload.get('signed_field_names', '')
    signed_parts = []
    for field_name in signed_field_names.split(',') if signed_field_names else []:
        field_name = field_name.strip()
        if not field_name:
            continue
        if field_name not in payload:
            raise EsewaVerificationError('The callback omitted a signed field.')
        signed_parts.append(f"{field_name}={payload[field_name]}")

    signed_data = ','.join(signed_parts)
    expected_signature = base64.b64encode(
        hmac.new(
            _secret_key().encode('utf-8'),
            signed_data.encode('utf-8'),
            hashlib.sha256,
        ).digest()
    ).decode('utf-8')

    if not hmac.compare_digest(expected_signature, payload.get('signature', '')):
        raise EsewaVerificationError('The eSewa callback signature is invalid.')
    if payload.get('status') != 'COMPLETE':
        raise EsewaVerificationError('The eSewa transaction is not complete.')
    return payload


def verify_transaction_with_gateway(*, product_code, total_amount, transaction_uuid):
    status_url = getattr(
        settings,
        'ESEWA_STATUS_URL',
        'https://rc-epay.esewa.com.np/api/epay/transaction/status/',
    )
    query = urlencode({
        'product_code': product_code,
        'total_amount': f"{total_amount:.2f}",
        'transaction_uuid': transaction_uuid,
    })
    try:
        with urlopen(f"{status_url}?{query}", timeout=15) as response:
            result = json.loads(response.read().decode('utf-8'))
    except Exception as exc:
        raise EsewaVerificationError('eSewa status verification is temporarily unavailable.') from exc

    if result.get('status') != 'COMPLETE':
        raise EsewaVerificationError('eSewa has not confirmed this transaction as complete.')
    if str(result.get('transaction_uuid')) != str(transaction_uuid):
        raise EsewaVerificationError('Transaction reference mismatch.')
    return result
