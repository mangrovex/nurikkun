import hmac
import time
from unittest.mock import patch

from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase

from ..client import Client, minor_units, valid_signature


class TestApi(TransactionCase):
    def test_signature(self):
        now = int(time.time())
        for stamp in (now, now - 302, now + 302):
            digest = hmac.digest(b"secret", f"{stamp}.{{}}".encode(), "sha256").hex()
            header = f"t={stamp},v1={digest}"
            self.assertEqual(valid_signature(b"{}", header, "secret"), stamp == now)
            self.assertFalse(valid_signature(b"{ }", header, "secret"))
            self.assertFalse(valid_signature(b"{}", header, "other"))

    def test_currency_and_mode(self):
        self.assertEqual(minor_units(1.005, "USD"), 101)
        for value, currency in [(12, "EUR"), (0, "CRC"), (0.01, "USD")]:
            with self.assertRaises(ValidationError):
                minor_units(value, currency)
        with self.assertRaises(ValidationError):
            Client("onvo_test_secret_key_example", True)

    @patch("odoo.addons.payment_onvo_pay_api.client.requests.request")
    def test_checkout(self, send):
        client = Client("onvo_test_secret_key_example", False)
        send.return_value.status_code = 201
        args = ("ORDER", 23.15, "CRC", ["card"], "https://example.org")
        for domain in ["other.example", "checkout.onvopay.com"]:
            url = f"https://{domain}/pay/s1"
            send.return_value.json.return_value = dict(mode="test", id="s1", url=url)
            if domain == "other.example":
                with self.assertRaises(ValidationError):
                    client.checkout(*args)
            else:
                self.assertEqual(client.checkout(*args), ("s1", url))
        self.assertEqual(
            send.call_args.kwargs["json"]["lineItems"][0]["unitAmount"], 2315
        )
        self.assertFalse(send.call_args.kwargs["allow_redirects"])
        send.return_value.status_code = 401
        with self.assertRaises(ValidationError):
            client.checkout(*args)
