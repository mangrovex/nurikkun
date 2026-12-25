from odoo import api, models
from odoo.exceptions import ValidationError


class PaymentProvider(models.Model):
    _inherit = "payment.provider"

    @api.model
    def _onvo_ensure_sinpe(self):
        """Include ONVO providers duplicated before this extension was installed."""
        template = self.env.ref("payment_onvo_pay_sinpe.payment_method_sinpe")
        providers = self.with_context(active_test=False).search(
            [("code", "=", "onvopaycard")]
        )
        for provider in providers:
            if "onvo_sinpe" not in provider.payment_method_ids.mapped("code"):
                template.copy({"provider_id": provider.id, "active": False})

    def _onvo_methods(self, currency, method):
        if method.code != "onvo_sinpe":
            return super()._onvo_methods(currency, method)
        if currency != "CRC" or not method.active or method.provider_id != self:
            raise ValidationError(
                self.env._("SINPE Móvil requires an active method and CRC.")
            )
        return ["mobile_number"]
