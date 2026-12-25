from unittest.mock import patch

from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase


class TestSinpe(TransactionCase):
    def test_currency_filter(self):
        provider = self.env.ref("payment_onvo_pay_card.payment_acquirer_onvopaycard")
        card = self.env.ref("payment_onvo_pay_card.payment_method_card")
        sinpe = self.env.ref("payment_onvo_pay_sinpe.payment_method_sinpe")
        self.assertEqual(
            sinpe.with_context(active_test=False).supported_currency_ids,
            self.env.ref("base.CRC"),
        )
        sinpe.active = False
        with self.assertRaises(ValidationError):
            provider._onvo_methods("CRC", sinpe)
        provider.write(
            {"active": True, "onvopaycard_secret_key": "onvo_test_secret_key_dummy"}
        )
        sinpe.active = True
        self.assertEqual(provider._onvo_methods("CRC", sinpe), ["mobile_number"])
        self.assertEqual(provider._onvo_methods("CRC", card), ["card"])
        with self.assertRaises(ValidationError):
            provider._onvo_methods("USD", sinpe)

    def test_older_provider_gets_one_disabled_method(self):
        provider = self.env.ref(
            "payment_onvo_pay_card.payment_acquirer_onvopaycard"
        ).copy()
        provider.payment_method_ids.filtered(
            lambda pm: pm.code == "onvo_sinpe"
        ).unlink()
        provider._onvo_ensure_sinpe()
        method = provider.payment_method_ids.filtered(
            lambda pm: pm.code == "onvo_sinpe"
        )
        self.assertEqual(len(method), 1)
        self.assertFalse(method.active)
        method.active = True
        provider._onvo_ensure_sinpe()
        self.assertEqual(
            provider.payment_method_ids.filtered(lambda pm: pm.code == "onvo_sinpe"),
            method,
        )
        self.assertTrue(method.active)

    @patch("odoo.addons.payment_onvo_pay_api.services.client.requests.request")
    def test_sinpe_checkout_and_confirmation(self, send):
        provider = self.env.ref("payment_onvo_pay_card.payment_acquirer_onvopaycard")
        provider.write(
            {
                "active": True,
                "is_live": False,
                "onvopaycard_secret_key": "onvo_test_secret_key_dummy",
                "onvopaycard_webhook_secret": "whsec_dummy",
            }
        )
        self.env["ir.config_parameter"].set_str(
            "web.base.url", "https://isp.example.org"
        )
        partner = self.env.company.partner_id
        crc = self.env.ref("base.CRC")
        crc.active = True
        method = self.env.ref("payment_onvo_pay_sinpe.payment_method_sinpe")
        method.active = True
        self.assertIn(
            method,
            provider._find_available_payment_methods(partner.id, currency_id=crc.id),
        )
        self.assertNotIn(
            method,
            provider._find_available_payment_methods(
                partner.id, currency_id=self.env.ref("base.USD").id
            ),
        )
        tx = self.env["payment.transaction"].create(
            {
                "provider_id": provider.id,
                "partner_id": partner.id,
                "payment_method_id": method.id,
                "amount": 1200,
                "currency_id": crc.id,
                "reference": "TEST-SINPE",
                "operation": "online_redirect",
            }
        )
        url = "https://checkout.onvopay.com/pay/session1"
        send.return_value.status_code = 201
        send.return_value.json.return_value = dict(id="session1", url=url, mode="test")
        self.assertIn(url, tx._get_processing_values()["redirect_form_html"])
        payload = send.call_args.kwargs["json"]
        self.assertEqual(payload["paymentMethodTypes"], ["mobile_number"])
        self.assertEqual(payload["lineItems"][0]["unitAmount"], 120000)
        self.assertEqual(payload["lineItems"][0]["currency"], "CRC")
        send.return_value.status_code = 200
        send.return_value.json.side_effect = [
            dict(
                id="session1",
                mode="test",
                status="complete",
                paymentStatus="paid",
                paymentIntentId="intent1",
            ),
            dict(
                id="intent1",
                mode="test",
                status="succeeded",
                currency="CRC",
                amount=120000,
            ),
        ]
        tx._onvo_sync()
        with self.registry_test_mode():
            self.env.ref("payment.processing_cron").method_direct_trigger()
        self.assertEqual(tx.state, "done")
        self.assertEqual(tx.provider_reference, "intent1")
        self.assertEqual(tx.payment_method_id, method)
