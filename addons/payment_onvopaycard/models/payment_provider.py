# -*- coding: utf-8 -*-
# Desarrollado por FacturaOdooCR.com
import logging
import re
from datetime import timedelta

from odoo import api, fields, models

from .. import onvopay

_logger = logging.getLogger(__name__)


def _context_mail_templates(env):
    return env["payment.provider"]._context_mail_templates()


class OnvopayPartner(models.Model):
    _inherit = "res.partner"

    onvopay_id = fields.Char(string="Cliente Onvopay", groups="base.group_user", required=False, copy=False)

    def _crear_onvopay(self, key):

        for partner in self:
            name = partner.name or "Cliente"
            description = "ID:" + str(partner.id)
            email = partner.email or ""

            if partner.phone:
                phone = self._onvopay_fix_phone(partner.phone)
            else:
                phone = ""

            # city = partner.county_id.name or ''
            country = partner.country_id.code or ""
            line1 = partner.street or ""
            line2 = partner.street2 or ""
            postalCode = partner.zip or ""
            state = partner.state_id.name or ""

            city = ""
            country = ""
            line1 = ""
            line2 = ""
            postalCode = ""
            state = ""

            cliente_onvo = onvopay.ApiOnvopayCard._crear_cliente(
                key,
                partner.id,
                name,
                description,
                email,
                phone,
                city,
                country,
                line1,
                line2,
                postalCode,
                state,
            )

            partner.onvopay_id = cliente_onvo.get("id")
            return cliente_onvo

    def _onvopay_fix_phone(self, phone):

        telefono = re.sub("[^0-9]", "", phone)
        largo = len(telefono)
        inicio1 = telefono[:3]

        tmp = ""
        if largo == 8:
            tmp = "+506" + telefono
        elif inicio1 == "506" and largo == 11:
            tmp = "+" + telefono
        else:
            tmp = ""

        return tmp


class PaymentProvider(models.Model):
    _inherit = "payment.provider"

    code = fields.Selection(
        selection_add=[("onvopaycard", "Onvo PAY Tarjetas")], ondelete={"onvopaycard": "set default"}
    )
    onvopaycard_metodopago = fields.Char(
        string="Método de pago",
        default="mobile_number",
        required_if_provider="onvopaycard",
        groups="base.group_user",
    )
    onvopaycard_secret_key = fields.Char(
        "Llave Secreta", required_if_provider="onvopaycard", groups="base.group_system"
    )
    onvopaycard_public_key = fields.Char(
        "Llave Pública", required_if_provider="onvopaycard", groups="base.group_user"
    )

    onvopaycard_enviar_mensaje_reintento = fields.Boolean(
        "Enviar mensaje si falla el intento de cargo", groups="base.group_user"
    )
    onvopaycard_enviar_mensaje_fallido = fields.Boolean(
        "Enviar mensaje si falla el cargo luego de todos los intentos", groups="base.group_user"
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
            "onvopaycard.onvopaycard_payment_received",
            raise_if_not_found=False,
        )

    @api.model
    def _default_pay_retry_mail_template_id(self):
        return self.env.ref(
            "payment_onvopaycard.onvopaycard_mail_template_auto_pay_retry",
            raise_if_not_found=False,
        )

    @api.model
    def _default_pay_fail_mail_template_id(self):
        return self.env.ref(
            "payment_onvopaycard.onvopaycard_mail_template_auto_pay_fail",
            raise_if_not_found=False,
        )

    @api.model
    def _context_mail_templates(self):
        """Return a context for use in mail templates."""
        default_model = self.env.ref("account.model_account_move")
        report_template = self.env.ref("account.account_invoices")
        return {
            "default_model_id": default_model.id,
            "default_email_from": "${(object.user_id.email and '%s <%s>' % "
            "(object.user_id.name, object.user_id.email)"
            " or '')|safe}",
            "default_partner_to": "${object.partner_id.id}",
            "default_lang": "${object.partner_id.lang}",
            "default_auto_delete": True,
            "report_template": report_template.id,
            "report_name": "Documento_${(object.number or '').replace('/','_')}"
            "_${object.state == 'draft' and 'draft' or ''}",
        }

    ##############################
    # TARJETAS
    ##############################

    def _get_default_payment_method_codes(self):
        if self.code == "onvopaycard":
            return {"card"}
        return super()._get_default_payment_method_codes()

    def _onvopaycard_payment_process(self, data):
        self.ensure_one()
        if not all(data.get(field) for field in ("cc_number", "cc_cvc", "cc_holder_name", "cc_expiry")):
            return False
        partner = self.env["res.partner"].browse(data["partner_id"])
        key = self.onvopaycard_secret_key
        if not partner.onvopay_id:
            partner._crear_onvopay(key)
        if not partner.onvopay_id:
            return False
        result = onvopay.ApiOnvopayCard._crear_metodo_pago_card(
            key,
            partner.onvopay_id,
            data["cc_number"].replace(" ", ""),
            data["cc_expiry"][:2],
            data["cc_expiry"][-2:],
            data["cc_cvc"],
            data["cc_holder_name"],
        )
        if result and result.get("status") == "active":
            return result.get("id")
        return False


class OnvopayAccountMove(models.Model):
    _inherit = "account.move"

    auto_pay_retry_hours = fields.Integer(
        string="Cantidad de horas antes de intentar nuevamente", required=False, copy=False
    )

    auto_pay_failed = fields.Datetime(
        string="Cantidad de horas antes de intentar nuevamente ", required=False, copy=False
    )

    auto_pay_attempts = fields.Integer(string="Cantidad intentos de cargo", required=False, copy=False)

    def _cargo_automatico(self):
        for invoice in self.try_lock_for_update():
            if (
                invoice.state != "posted"
                or invoice.move_type != "out_invoice"
                or invoice.amount_residual <= 0
            ):
                continue
            if invoice.transaction_ids.filtered(
                lambda tx: (
                    tx.state in ("pending", "authorized", "draft")
                    or (tx.state == "done" and not tx.is_post_processed)
                )
            ):
                continue
            token = invoice.partner_id.payment_token_ids.filtered(
                lambda t: (
                    t.autopay
                    and t.provider_id.code == "onvopaycard"
                    and t.provider_id.company_id == invoice.company_id
                    and t.provider_id.active
                    and t.provider_id.is_live
                )
            )[:1]
            if not token:
                continue
            provider = token.provider_id
            if invoice.auto_pay_attempts >= provider.auto_pay_retries:
                continue
            if (
                invoice.auto_pay_failed
                and invoice.auto_pay_failed + timedelta(hours=provider.auto_pay_retry_hours)
                > fields.Datetime.now()
            ):
                continue
            tx = self.env["payment.transaction"].create(
                {
                    "partner_id": invoice.partner_id.id,
                    "amount": invoice.amount_residual,
                    "token_id": token.id,
                    "invoice_ids": [fields.Command.set(invoice.ids)],
                    "provider_id": provider.id,
                    "payment_method_id": token.payment_method_id.id,
                    "operation": "offline",
                    "currency_id": invoice.currency_id.id,
                    "reference": self.env["payment.transaction"]._compute_reference(
                        "onvopaycard", prefix=invoice.name
                    ),
                }
            )
            invoice.auto_pay_attempts += 1
            tx._charge_with_token()

    @api.model
    def _cron_cargosautomaticos(self):
        self.env["payment.transaction"]._onvopaycard_process()
        self.search(
            [
                ("move_type", "=", "out_invoice"),
                ("state", "=", "posted"),
                ("payment_state", "in", ["not_paid", "partial"]),
                ("partner_id.payment_token_ids.autopay", "=", True),
            ]
        )._cargo_automatico()
