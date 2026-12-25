from uuid import uuid4

from odoo import fields, models
from odoo.exceptions import AccessError, ValidationError


class OnvoCheckoutTest(models.TransientModel):
    _name = "onvo.checkout.test"
    _inherit = "onvo.checkout.mixin"
    _description = "Prueba de ONVO Checkout"

    provider_id = fields.Many2one("payment.provider", required=True, readonly=True)
    currency = fields.Selection(
        [("CRC", "CRC 1.000,00"), ("USD", "USD 1,00")],
        string="Importe de prueba",
        default="CRC",
        required=True,
    )
    checkout_url = fields.Char(string="Enlace de prueba", readonly=True)
    result = fields.Selection(
        [
            ("pending", "Pendiente de confirmación"),
            ("paid", "Pago de prueba verificado"),
            ("expired", "Sesión vencida"),
        ],
        readonly=True,
        string="Resultado",
    )

    def _test_client(self):
        self.ensure_one()
        self.check_access("write")
        if not self.env.user.has_group("base.group_system"):
            raise AccessError(
                self.env._("Solo los administradores pueden probar ONVO.")
            )
        provider = self.provider_id
        provider.check_access("read")
        if (
            provider.company_id not in self.env.companies
            or provider.code != "onvopaycard"
            or provider.is_live
            or not provider.active
        ):
            raise ValidationError(
                self.env._("Seleccione un proveedor ONVO activo en modo de prueba.")
            )
        return provider._onvo_client()

    def _reopen(self):
        return {
            "type": "ir.actions.act_window",
            "name": self.env._("Probar ONVO Checkout"),
            "res_model": self._name,
            "res_id": self.id,
            "view_mode": "form",
            "target": "new",
        }

    def action_start(self):
        client = self._test_client()
        url = self._onvo_start_session(
            client,
            f"TEST-{uuid4().hex}",
            1000 if self.currency == "CRC" else 1,
            self.currency,
            None,
            self.provider_id.get_base_url(),
            preview=True,
        )
        self.write({"checkout_url": url, "result": "pending"})
        return self._reopen()

    def action_check(self):
        client = self._test_client()
        result = self._onvo_session_status(
            client, 1000 if self.currency == "CRC" else 1, self.currency
        )
        if result:
            self.result = "paid" if result["status"] == "succeeded" else "expired"
        return self._reopen()
