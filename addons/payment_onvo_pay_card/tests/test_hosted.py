from unittest.mock import patch

from odoo.exceptions import AccessError, ValidationError
from odoo.tests import TransactionCase
from odoo.addons.payment_onvo_pay_api.services.client import Client


class TestHosted(TransactionCase):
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
        self.env["ir.config_parameter"].set_str("web.base.url", "https://isp.example")
        self.wizard = self.env["onvo.checkout.test"].create(
            {"provider_id": self.provider.id}
        )
        self.session = dict(
            id="abc123", mode="test", url="https://checkout.onvopay.com/pay/abc123"
        )

    def test_hosted_is_opt_in(self):
        method = self.env.ref("payment_onvo_pay_card.payment_method_checkout")
        method.active = False
        with self.assertRaises(ValidationError):
            self.provider._onvo_methods("CRC", method)
        method.active = True
        self.provider._onvo_ensure_hosted_method()
        self.assertTrue(method.active)
        tx = self.env["payment.transaction"].create(
            {
                "provider_id": self.provider.id,
                "partner_id": self.env.company.partner_id.id,
                "payment_method_id": method.id,
                "currency_id": self.env.ref("base.USD").id,
                "amount": 20,
                "reference": "HOSTED-1",
                "operation": "online_redirect",
            }
        )
        with patch.object(Client, "_request", return_value=self.session) as call:
            self.assertIn(
                self.session["url"], tx._get_processing_values()["redirect_form_html"]
            )
        payload = call.call_args.args[2]
        self.assertNotIn("paymentMethodTypes", payload)
        self.assertEqual(payload["redirectUrl"], "https://isp.example/payment/status")
        self.assertEqual(tx.onvo_session_id, "abc123")

    def test_sandbox_link_without_accounting(self):
        transactions = self.env["payment.transaction"]
        before = transactions.search_count([])
        for code, units in [("CRC", 100000), ("USD", 100)]:
            wizard = self.env["onvo.checkout.test"].create(
                {"provider_id": self.provider.id, "currency": code}
            )
            with patch.object(Client, "_request", return_value=self.session) as call:
                wizard.action_start()
                payload = call.call_args.args[2]
                self.assertEqual(payload["lineItems"][0]["unitAmount"], units)
                self.assertEqual(payload["redirectUrl"], "https://isp.example/")
                self.assertEqual(wizard.checkout_url, self.session["url"])
                with self.assertRaises(ValidationError):
                    wizard.action_start()
                call.assert_called_once()
            with patch.object(
                Client,
                "_request",
                side_effect=[
                    dict(
                        self.session,
                        status="complete",
                        paymentStatus="paid",
                        paymentIntentId="pi1",
                    ),
                    dict(
                        id="pi1",
                        mode="test",
                        status="succeeded",
                        currency=code,
                        amount=units,
                    ),
                ],
            ):
                wizard.action_check()
            self.assertEqual(wizard.result, "paid")
        self.assertEqual(transactions.search_count([]), before)

    def test_no_live_preview(self):
        self.provider.write(
            {"is_live": True, "onvopaycard_secret_key": "onvo_live_secret_key_dummy"}
        )
        with patch.object(Client, "_request") as call:
            for action in (self.wizard.action_start, self.wizard.action_check):
                with self.assertRaises(ValidationError):
                    action()
            call.assert_not_called()

    def test_public_user_cannot_preview(self):
        with self.assertRaises(AccessError):
            self.wizard.with_user(self.env.ref("base.public_user")).action_start()
