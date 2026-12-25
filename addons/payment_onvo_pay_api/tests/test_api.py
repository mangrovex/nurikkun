import hmac
import time
from unittest.mock import patch

from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase

from ..services.client import Client, minor_units, valid_signature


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

    @patch("odoo.addons.payment_onvo_pay_api.services.client.requests.request")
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

    @patch("odoo.addons.payment_onvo_pay_api.services.client.requests.request")
    def test_invalid_method_never_leaves_odoo(self, send):
        client = Client("onvo_test_secret_key_dummy", False)
        for currency, methods in [
            ("USD", ["mobile_number"]),
            ("CRC", []),
            ("CRC", ["unknown"]),
        ]:
            with self.assertRaises(ValidationError):
                client.checkout("TX", 1000, currency, methods, "https://example.org")
        send.assert_not_called()

    def test_open_session_does_not_confirm_payment(self):
        client = Client("onvo_test_secret_key_dummy", False)
        with (
            patch.object(
                client,
                "session",
                return_value={
                    "id": "s1",
                    "mode": "test",
                    "status": "open",
                    "paymentStatus": "unpaid",
                },
            ),
            patch.object(client, "intent") as intent,
        ):
            self.assertIsNone(client.payment_status(1500, "CRC", session_id="s1"))
            intent.assert_not_called()

    def test_session_total_must_match(self):
        client = Client("onvo_test_secret_key_dummy", False)
        session = dict(
            id="s1",
            mode="test",
            status="complete",
            paymentStatus="paid",
            paymentIntentId="i1",
        )
        for change in ({"amountTotal": 2}, {"currency": "USD"}):
            with (
                patch.object(client, "session", return_value=session | change),
                patch.object(client, "intent") as intent,
                self.assertRaises(ValidationError),
            ):
                client.payment_status(1000, "CRC", session_id="s1")
            intent.assert_not_called()

    def test_preview_rejects_live_and_insecure_urls(self):
        for live, site in [
            (True, "https://isp.example"),
            (False, "http://isp.example"),
            (False, "https://isp.example:8080"),
            (False, "https://"),
        ]:
            client = Client(
                "onvo_live_secret_key_dummy" if live else "onvo_test_secret_key_dummy",
                live,
            )
            with (
                patch.object(client, "_request") as call,
                self.assertRaises(ValidationError),
            ):
                client.checkout("test", 1, "USD", None, site, preview=True)
            call.assert_not_called()
