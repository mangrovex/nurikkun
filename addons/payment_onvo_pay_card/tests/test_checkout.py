import hmac
import time
from unittest.mock import patch

from odoo.exceptions import ValidationError
from odoo.tests import HttpCase, TransactionCase, tagged
from odoo.addons.payment_onvo_pay_api.services.client import Client


class TestCheckout(TransactionCase):
    def setUp(self):
        super().setUp()
        self.provider = self.env.ref(
            "payment_onvo_pay_card.payment_acquirer_onvopaycard"
        )
        self.provider.write(
            {
                "active": True,
                "is_live": False,
                "onvopaycard_secret_key": "onvo_test_secret_key_dummy",
                "onvopaycard_webhook_secret": "whsec_dummy",
            }
        )
        self.tx = self.env["payment.transaction"].create(
            {
                "provider_id": self.provider.id,
                "partner_id": self.env.company.partner_id.id,
                "payment_method_id": self.env.ref(
                    "payment_onvo_pay_card.payment_method_card"
                ).id,
                "amount": 12,
                "currency_id": self.env.ref("base.USD").id,
                "reference": "CHECKOUT-ONVO",
                "operation": "online_redirect",
            }
        )
        self.session = dict(
            id="s1",
            mode="test",
            status="complete",
            paymentStatus="paid",
            paymentIntentId="i1",
        )
        self.intent = dict(
            id="i1", mode="test", status="succeeded", amount=1200, currency="USD"
        )

    def test_redirect(self):
        url = "https://checkout.onvopay.com/pay/s1"
        with patch.object(Client, "checkout", return_value=("s1", url)) as checkout:
            html = self.tx._get_processing_values()["redirect_form_html"]
            self.assertIn(url, html)
            self.assertNotIn("cc_number", html)
            self.assertEqual(self.tx.onvo_session_id, "s1")
            with self.assertRaises(ValidationError):
                self.tx._get_processing_values()
            checkout.assert_called_once()

    def test_verified_once(self):
        self.tx.with_context(payment_safe_write=True).onvo_session_id = "s1"
        with (
            patch.object(Client, "session", return_value=self.session),
            patch.object(Client, "intent", return_value=self.intent) as fetch,
        ):
            self.tx._onvopaycard_process()
            self.tx._onvo_sync()
            fetch.assert_called_once()
        with self.registry_test_mode():
            self.env.ref("payment.processing_cron").method_direct_trigger()
        self.assertEqual(self.tx.state, "done")
        self.assertEqual(self.tx.provider_reference, "i1")

    def test_mismatches(self):
        self.tx.with_context(payment_safe_write=True).onvo_session_id = "s1"
        for change in (
            dict(id="other"),
            dict(mode="live"),
            dict(amount=100),
            dict(currency="CRC"),
        ):
            with (
                patch.object(Client, "session", return_value=self.session),
                patch.object(Client, "intent", return_value=self.intent | change),
                self.assertRaises(ValidationError),
            ):
                self.tx._onvo_sync()
        self.assertFalse(
            self.env["payment.data"].search_count([("transaction_id", "=", self.tx.id)])
        )

    def test_uncertain_token_charge(self):
        self.provider.write(
            {"is_live": True, "onvopaycard_secret_key": "onvo_live_secret_key_dummy"}
        )
        self.tx.with_context(payment_safe_write=True).is_live = True
        intent = dict(self.intent, status="requires_payment_method", mode="live")
        with (
            patch.object(Client, "create_intent", return_value=intent),
            patch.object(
                Client, "confirm", side_effect=ValidationError("timeout")
            ) as confirm,
        ):
            self.tx._onvo_charge("token_example")
            confirm.assert_called_once()
        with self.registry_test_mode():
            self.env.ref("payment.processing_cron").method_direct_trigger()
        self.assertEqual(self.tx.state, "pending")
        self.assertEqual(self.tx.onvopaycard_txnid, "i1")

    def test_expiry(self):
        self.tx.with_context(payment_safe_write=True).onvo_session_id = "s1"
        session = dict(self.session, status="expired", paymentStatus="unpaid")
        with patch.object(Client, "session", return_value=session):
            self.tx._onvo_sync()
        with self.registry_test_mode():
            self.env.ref("payment.processing_cron").method_direct_trigger()
        self.assertEqual(self.tx.state, "cancel")


@tagged("-at_install", "post_install")
class TestWebhook(HttpCase):
    def test_signed_request(self):
        provider = self.env.ref("payment_onvo_pay_card.payment_acquirer_onvopaycard")
        provider.write(
            {
                "active": True,
                "onvopaycard_secret_key": "onvo_test_secret_key_dummy",
                "onvopaycard_webhook_secret": "whsec_dummy",
            }
        )
        route = f"/payment/onvopaycard/webhook/{provider.id}"
        now = int(time.time())
        body = b'{"type":"webhook_endpoint.test"}'
        digest = hmac.digest(
            b"whsec_dummy", str(now).encode() + b"." + body, "sha256"
        ).hex()
        headers = {
            "Content-Type": "application/json",
            "X-Onvo-Signature": f"t={now},v1={digest}",
        }
        self.assertEqual(
            self.url_open(route, data=body, headers=headers).status_code, 200
        )
        self.assertEqual(
            self.url_open(route, data=body + b" ", headers=headers).status_code, 403
        )

    def test_repeated_webhook(self):
        provider = self.env.ref("payment_onvo_pay_card.payment_acquirer_onvopaycard")
        provider.write(
            {
                "active": True,
                "is_live": False,
                "onvopaycard_secret_key": "onvo_test_secret_key_dummy",
                "onvopaycard_webhook_secret": "whsec_dummy",
            }
        )
        tx = self.env["payment.transaction"].create(
            {
                "provider_id": provider.id,
                "partner_id": self.env.company.partner_id.id,
                "payment_method_id": self.env.ref(
                    "payment_onvo_pay_card.payment_method_card"
                ).id,
                "amount": 12,
                "currency_id": self.env.ref("base.USD").id,
                "reference": "HTTP-ONVO",
                "operation": "online_redirect",
                "onvo_session_id": "s2",
            }
        )
        route = f"/payment/onvopaycard/webhook/{provider.id}"
        now = int(time.time())
        body = (
            b'{"type":"checkout_session.succeeded","mode":"test",'
            b'"data":{"object":{"object":"checkout_session","id":"s2"}}}'
        )
        digest = hmac.digest(
            b"whsec_dummy", str(now).encode() + b"." + body, "sha256"
        ).hex()
        headers = {
            "Content-Type": "application/json",
            "X-Onvo-Signature": f"t={now},v1={digest}",
        }
        session = dict(
            id="s2",
            mode="test",
            status="complete",
            paymentStatus="paid",
            paymentIntentId="i2",
        )
        intent = dict(
            id="i2", mode="test", status="succeeded", amount=1200, currency="USD"
        )
        with (
            patch.object(Client, "session", return_value=session),
            patch.object(Client, "intent", return_value=intent) as fetch,
        ):
            for _ in range(2):
                self.assertEqual(
                    self.url_open(route, data=body, headers=headers).status_code, 200
                )
            fetch.assert_called_once()
        self.assertEqual(
            self.env["payment.data"].search_count([("transaction_id", "=", tx.id)]), 1
        )
