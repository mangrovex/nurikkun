from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase


class TestOnvo(TransactionCase):
    def test_provider_methods(self):
        provider = self.env.ref("payment_onvo_pay_card.payment_acquirer_onvopaycard")
        self.assertEqual(provider.code, "onvopaycard")
        self.assertIn(
            "card",
            provider.with_context(active_test=False).payment_method_ids.mapped("code"),
        )

    def test_payment(self):
        provider = self.env.ref("payment_onvo_pay_card.payment_acquirer_onvopaycard")
        tx = self.env["payment.transaction"].create(
            {
                "provider_id": provider.id,
                "partner_id": self.env.company.partner_id.id,
                "payment_method_id": self.env.ref(
                    "payment_onvo_pay_card.payment_method_card"
                ).id,
                "amount": 12,
                "currency_id": self.env.company.currency_id.id,
                "reference": "TEST-ONVO",
            }
        )
        tx._record(
            {
                "status": "succeeded",
                "amount": 1200,
                "currency": tx.currency_id.name,
                "id": "test",
            }
        )
        with self.registry_test_mode():
            self.env.ref("payment.processing_cron").method_direct_trigger()
        self.assertEqual(tx.state, "done")

    def test_invalid_amount(self):
        provider = self.env.ref("payment_onvo_pay_card.payment_acquirer_onvopaycard")
        tx = self.env["payment.transaction"].create(
            {
                "provider_id": provider.id,
                "partner_id": self.env.company.partner_id.id,
                "payment_method_id": self.env.ref(
                    "payment_onvo_pay_card.payment_method_card"
                ).id,
                "amount": 12,
                "currency_id": self.env.company.currency_id.id,
                "reference": "TEST-AMOUNT",
            }
        )
        tx._record_onvo(
            {
                "status": "succeeded",
                "amount": 100,
                "currency": tx.currency_id.name,
                "id": "invalid",
            }
        )
        with self.registry_test_mode():
            self.env.ref("payment.processing_cron").method_direct_trigger()
        self.assertEqual(tx.state, "error")

    def test_disabled_card_is_rejected(self):
        provider = self.env.ref("payment_onvo_pay_card.payment_acquirer_onvopaycard")
        card = self.env.ref("payment_onvo_pay_card.payment_method_card")
        card.active = False
        with self.assertRaises(ValidationError):
            provider._onvo_methods("CRC", card)
