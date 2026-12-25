from odoo import Command
from odoo.tests import TransactionCase, tagged


@tagged("-at_install", "post_install")
class TestOnvoPos(TransactionCase):
    def test_online_pos_method(self):
        """Exercise Odoo's optional POS bridge without requiring a POS installation."""
        if (
            "pos.payment.method" not in self.env
            or "online_payment_provider_ids"
            not in self.env["pos.payment.method"]._fields
        ):
            self.skipTest("Requires pos_online_payment")
        provider = self.env.ref("payment_onvo_pay_card.payment_acquirer_onvopaycard")
        provider.write({"active": True, "is_live": False, "is_published": True})
        hosted = self.env.ref("payment_onvo_pay_card.payment_method_checkout")
        hosted.active = True
        method = self.env["pos.payment.method"].create(
            {
                "name": "ONVO POS test",
                "type": "online",
                "company_id": provider.company_id.id,
                "online_payment_provider_ids": [Command.set(provider.ids)],
            }
        )
        currency = self.env.ref("base.USD")
        currency.active = True
        partner = self.env.company.partner_id
        available = provider._find_available_providers(
            provider.company_id.id, partner.id, 20.0, currency_id=currency.id
        )
        eligible = method._get_online_payment_providers() & available
        self.assertEqual(eligible, provider)
        self.assertIn(
            hosted,
            eligible._find_available_payment_methods(
                partner.id, currency_id=currency.id
            ),
        )
