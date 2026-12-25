# -*- coding: utf-8 -*-
from odoo import api, fields, models
from odoo.exceptions import ValidationError

from odoo.addons.payment_onvo_pay_api.services.client import (
    Client,
    SUPPORTED_CURRENCIES,
)


def _context_mail_templates(env):
    return env["payment.provider"]._context_mail_templates()


class PaymentProvider(models.Model):
    _inherit = "payment.provider"

    code = fields.Selection(
        selection_add=[("onvopaycard", "Onvo PAY Tarjetas")],
        ondelete={"onvopaycard": "set default"},
    )
    onvopaycard_webhook_secret = fields.Char(
        "Secreto del webhook ONVO",
        groups="base.group_system",
        required_if_provider="onvopaycard",
        copy=False,
    )
    onvo_webhook_url = fields.Char(compute="_compute_onvo_webhook_url")

    @api.depends("company_id")
    def _compute_onvo_webhook_url(self):
        for provider in self:
            provider.onvo_webhook_url = (
                f"{provider.get_base_url()}/payment/onvopaycard/webhook/{provider.id}"
            )

    onvopaycard_secret_key = fields.Char(
        "Llave Secreta",
        copy=False,
        required_if_provider="onvopaycard",
        groups="base.group_system",
    )

    onvopaycard_enviar_mensaje_reintento = fields.Boolean(
        "Enviar mensaje si falla el intento de cargo", groups="base.group_user"
    )
    onvopaycard_enviar_mensaje_fallido = fields.Boolean(
        "Enviar mensaje si falla el cargo luego de todos los intentos",
        groups="base.group_user",
    )

    pay_retry_mail_template_id = fields.Many2one(
        "mail.template",
        string="Aviso de reintento",
        default=lambda self: self.env.ref(
            "payment_onvo_pay_card.onvopaycard_mail_template_auto_pay_retry",
            raise_if_not_found=False,
        ),
        domain="[('model', '=', 'account.move')]",
        context=_context_mail_templates,
    )
    pay_fail_mail_template_id = fields.Many2one(
        "mail.template",
        string="Aviso de fallo definitivo",
        default=lambda self: self.env.ref(
            "payment_onvo_pay_card.onvopaycard_mail_template_auto_pay_fail",
            raise_if_not_found=False,
        ),
        domain="[('model', '=', 'account.move')]",
        context=_context_mail_templates,
    )
    auto_pay_retries = fields.Integer(
        default=3, string="Máximo de intentos por factura"
    )
    auto_pay_retry_hours = fields.Integer(default=24, string="Horas entre intentos")

    @api.model
    def _context_mail_templates(self):
        """Return a context for use in mail templates."""
        default_model = self.env.ref("account.model_account_move")
        return {
            "default_model_id": default_model.id,
            "default_partner_to": "{{ object.partner_id.id }}",
            "default_lang": "{{ object.partner_id.lang }}",
            "default_auto_delete": True,
        }

    def _get_default_payment_method_codes(self):
        if self.code == "onvopaycard":
            return {"card"}
        return super()._get_default_payment_method_codes()

    def _onvo_client(self):
        self.ensure_one()
        return Client(self.onvopaycard_secret_key, self.is_live)

    def _onvo_methods(self, currency, method):
        if (
            method.active
            and method.provider_id == self
            and method.code == "onvo_checkout"
        ):
            return None
        if not method.active or method.provider_id != self or method.code != "card":
            raise ValidationError(self.env._("Invalid ONVO payment method."))
        return ["card"]

    def _get_supported_currencies(self):
        currencies = super()._get_supported_currencies()
        if self.code == "onvopaycard":
            return currencies.filtered(lambda c: c.name in SUPPORTED_CURRENCIES)
        return currencies

    @api.model
    def _onvo_ensure_hosted_method(self):
        self._onvo_register_method("payment_onvo_pay_card.payment_method_checkout")

    @api.model
    def _onvo_register_method(self, xmlid):
        """Backfill existing providers without overriding their activation settings."""
        template = self.env.ref(xmlid)
        providers = self.with_context(active_test=False).search(
            [("code", "=", "onvopaycard")]
        )
        for provider in providers:
            if template.code not in provider.payment_method_ids.mapped("code"):
                template.copy({"provider_id": provider.id, "active": False})
