"""ONVO REST and signed webhook contract. Never log HTTP bodies or credentials."""

import hashlib
import hmac
import re
import time
from decimal import Decimal, ROUND_HALF_UP
from urllib.parse import urlsplit

import requests

from odoo.exceptions import ValidationError
from odoo.tools.translate import LazyTranslate

_ = LazyTranslate(__name__)
SUPPORTED_CURRENCIES = ("CRC", "USD")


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
    if currency not in SUPPORTED_CURRENCIES or amount <= 0:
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

    def checkout(
        self, reference, amount, currency, methods, base_url, *, preview=False
    ):
        if (
            methods is not None
            and methods != ["card"]
            and not (methods == ["mobile_number"] and currency == "CRC")
        ):
            raise ValidationError(_("Invalid ONVO payment method."))
        if preview and self.mode != "test":
            raise ValidationError(_("Test checkouts cannot use live credentials."))
        try:
            site = urlsplit(base_url)
            valid = (
                site.scheme == "https"
                and site.hostname
                and site.port in (None, 443)
                and not site.username
                and not site.password
                and not site.query
                and not site.fragment
            )
        except ValueError:
            valid = False
        if not valid:
            raise ValidationError(_("ONVO requires an HTTPS site URL."))
        # The preview must not redirect a shopper to an unrelated monitored transaction.
        return_url = base_url.rstrip("/") + ("/" if preview else "/payment/status")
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
                # Only the explicit hosted option delegates method selection to the merchant.
                **({"paymentMethodTypes": methods} if methods is not None else {}),
                "redirectUrl": return_url,
                "cancelUrl": return_url,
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

    def _matches_intent(self, intent, intent_id, amount, currency):
        return (
            intent.get("id") == intent_id
            and intent.get("mode") == self.mode
            and intent.get("currency") == currency
            and type(intent.get("amount")) is int
            and intent["amount"] == minor_units(amount, currency)
        )

    def payment_status(self, amount, currency, *, session_id=None, intent_id=None):
        """Return a verified result or None while the hosted session is open."""
        if session_id:
            session = self.session(session_id)
            if session.get("id") != session_id or session.get("mode") != self.mode:
                raise ValidationError(_("Unexpected ONVO checkout session."))
            # Some responses include totals, others only the linked payment intent.
            if (
                "amountTotal" in session
                and session["amountTotal"] != minor_units(amount, currency)
            ) or ("currency" in session and session["currency"] != currency):
                raise ValidationError(
                    _("ONVO payment details do not match this transaction.")
                )
            state = session.get("status"), session.get("paymentStatus")
            if state == ("expired", "unpaid"):
                return {"status": "expired", "session": session_id}
            if state != ("complete", "paid"):
                return None
            intent_id = identifier(session.get("paymentIntentId"))
        intent = self.intent(identifier(intent_id))
        if not self._matches_intent(intent, intent_id, amount, currency):
            raise ValidationError(
                _("ONVO payment details do not match this transaction.")
            )
        if session_id and intent.get("status") != "succeeded":
            return None
        return intent

    def charge_token(self, token, amount, currency, reference):
        """A lost confirmation must be reconciled before any new charge."""
        identifier(token)
        intent = self.create_intent(amount, currency, reference)
        intent_id = identifier(intent.get("id"))
        if intent.get(
            "status"
        ) != "requires_payment_method" or not self._matches_intent(
            intent, intent_id, amount, currency
        ):
            raise ValidationError(_("Unexpected ONVO intent."))
        try:
            result = self.confirm(intent_id, token)
        except ValidationError:
            result = {}
        if self._matches_intent(result, intent_id, amount, currency) and result.get(
            "status"
        ) in ("succeeded", "canceled", "failed"):
            return result
        return dict(intent, status="pending")
