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
