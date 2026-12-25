# -*- coding: utf-8 -*-
# Desarrollado por FacturaOdooCR.com
from odoo import api, fields, models
from odoo.exceptions import ValidationError
from odoo.addons.payment_onvo_pay_api.client import Client
from ..const import SUPPORTED_CURRENCIES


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
        copy=False,
    )
    onvo_webhook_url = fields.Char(compute="_compute_onvo_webhook_url")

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
    onvopaycard_public_key = fields.Char("Llave Pública", groups="base.group_user")

    onvopaycard_enviar_mensaje_reintento = fields.Boolean(
        "Enviar mensaje si falla el intento de cargo", groups="base.group_user"
    )
    onvopaycard_enviar_mensaje_fallido = fields.Boolean(
        "Enviar mensaje si falla el cargo luego de todos los intentos",
        groups="base.group_user",
    )

    save_token = fields.Selection(
        [
            ("on", "Activo"),
            ("off", "Inactivo"),
        ],
        string="Crear token para cargo automático",
        default="off",
        required=False,
    )

    pay_retry_mail_template_id = fields.Many2one(
        string="Plantilla de mensaje de reinitento de cargo automático",
        comodel_name="mail.template",
        default=lambda s: s._default_pay_retry_mail_template_id(),
        domain="[('model', '=', 'account.move')]",
        context=_context_mail_templates,
        help="Si el cargo automático falla se enviará esta notificación y "
        "se reintentará nuevamente generar el cargo al "
        "cliente.",
    )
    pay_fail_mail_template_id = fields.Many2one(
        string="Plantilla de mensaje de fallo en cargo automático",
        comodel_name="mail.template",
        default=lambda s: s._default_pay_fail_mail_template_id(),
        domain="[('model', '=', 'account.move')]",
        context=_context_mail_templates,
        help="Si alcansa el número máximo de intentos de cargo y este automático falla, este mensaje será enviado "
        "indicando al cliente que no se ha completado el cargo",
    )

    auto_pay_retries = fields.Integer(
        default=3,
        string="Cantidad de veces por defecto que se intentara realizar un cargo",
        help="Cantidad de veces que se va a intentar realizar el cargo antes de darlo por rechazado.",
    )
    auto_pay_retry_hours = fields.Integer(
        default=24,
        string="Cantidad de horas que debe de esperar el sistema antes de intentar realizar el cargo",
        help="Numero de horas que debe de esperar antes de reintentar generar el cargo.",
    )

    @api.model
    def _default_payment_mail_template_id(self):
        return self.env.ref(
            "payment_onvo_pay_card.onvopaycard_payment_received",
            raise_if_not_found=False,
        )

    @api.model
    def _default_pay_retry_mail_template_id(self):
        return self.env.ref(
            "payment_onvo_pay_card.onvopaycard_mail_template_auto_pay_retry",
            raise_if_not_found=False,
        )

    @api.model
    def _default_pay_fail_mail_template_id(self):
        return self.env.ref(
            "payment_onvo_pay_card.onvopaycard_mail_template_auto_pay_fail",
            raise_if_not_found=False,
        )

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
        if method.provider_id != self or method.code != "card":
            raise ValidationError(self.env._("Invalid ONVO payment method."))
        return ["card"]

    def _get_supported_currencies(self):
        currencies = super()._get_supported_currencies()
        if self.code == "onvopaycard":
            return currencies.filtered(lambda c: c.name in SUPPORTED_CURRENCIES)
        return currencies
