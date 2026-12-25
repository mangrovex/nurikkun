"""ONVO REST and signed webhook contract. Never log HTTP bodies or credentials."""

import hashlib
import hmac
import re
import time
from decimal import Decimal, ROUND_HALF_UP
from urllib.parse import urlsplit

import requests

from odoo.tools.translate import LazyTranslate
from odoo.exceptions import ValidationError

_ = LazyTranslate(__name__)


def valid_signature(body, header, secret):
    if not secret or not header or len(header) > 1024:
        return False
    parts = [part.strip().partition("=") for part in header.split(",")]
    timestamps = [value for name, _, value in parts if name == "t"]
    if len(timestamps) != 1 or not re.fullmatch(r"[0-9]{1,12}", timestamps[0]):
        return False
    timestamp = timestamps[0]
    if abs(int(time.time()) - int(timestamp)) > 300:
        return False
    signed = timestamp.encode() + b"." + body
    digest = hmac.new(secret.encode(), signed, hashlib.sha256).hexdigest()
    return any(
        hmac.compare_digest(value.lower(), digest)
        for name, _, value in parts
        if name == "v1" and re.fullmatch(r"[a-fA-F0-9]{64}", value)
    )


def minor_units(amount, currency):
    if currency not in ("CRC", "USD") or amount <= 0:
        raise ValidationError(_("ONVO requires a positive amount in CRC or USD."))
    units = int(
        (Decimal(str(amount)) * 100).quantize(Decimal(1), rounding=ROUND_HALF_UP)
    )
    if not units or (currency == "USD" and units < 50):
        raise ValidationError(_("The amount is below the ONVO minimum."))
    return units


def identifier(value):
    if not isinstance(value, str) or not re.fullmatch(r"[a-zA-Z0-9_-]{1,128}", value):
        raise ValidationError(_("Invalid ONVO identifier."))
    return value


class Client:
    def __init__(self, key, live):
        self.mode = "live" if live else "test"
        if not key or not key.startswith(f"onvo_{self.mode}_secret_key_"):
            raise ValidationError(
                _("The ONVO secret key does not match the payment mode.")
            )
        self._key = key

    def _request(self, method, path, payload=None):
        try:
            response = requests.request(
                method,
                f"https://api.onvopay.com/v1/{path}",
                headers={"Authorization": f"Bearer {self._key}"},
                json=payload,
                timeout=(4, 15),
                allow_redirects=False,
            )
            if response.status_code in (200, 201):
                data = response.json()
                if isinstance(data, dict):
                    return data
        except (requests.RequestException, ValueError):
            pass
        raise ValidationError(
            _("ONVO did not return a valid response. Check the payment status.")
        )

    def checkout(self, reference, amount, currency, methods, base_url):
        if not base_url.startswith("https://"):
            raise ValidationError(_("ONVO requires an HTTPS site URL."))
        result = self._request(
            "POST",
            "checkout/sessions/one-time-link",
            {
                "lineItems": [
                    {
                        "quantity": 1,
                        "unitAmount": minor_units(amount, currency),
                        "currency": currency,
                        "description": reference,
                    }
                ],
                "paymentMethodTypes": methods,
                "redirectUrl": base_url.rstrip("/") + "/payment/status",
                "cancelUrl": base_url.rstrip("/") + "/payment/status",
                "metadata": {"odooReference": reference},
            },
        )
        session = identifier(result.get("id"))
        url = result.get("url")
        if not isinstance(url, str) or not url.startswith(
            "https://checkout.onvopay.com/"
        ):
            raise ValidationError(_("Invalid ONVO checkout URL."))
        if result.get("mode") != self.mode or urlsplit(url).path != f"/pay/{session}":
            raise ValidationError(_("Unexpected ONVO checkout session."))
        return session, url

    def intent(self, intent_id):
        return self._request("GET", f"payment-intents/{identifier(intent_id)}")

    def session(self, session_id):
        return self._request("GET", f"checkout/sessions/{identifier(session_id)}")

    def create_intent(self, amount, currency, reference):
        return self._request(
            "POST",
            "payment-intents",
            {
                "amount": minor_units(amount, currency),
                "currency": currency,
                "description": reference,
            },
        )

    def confirm(self, intent_id, token):
        return self._request(
            "POST",
            f"payment-intents/{identifier(intent_id)}/confirm",
            {"paymentMethodId": identifier(token)},
        )
