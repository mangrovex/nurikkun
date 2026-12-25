# -*- coding: utf-8 -*-
# Desarrollado por FacturaOdooCR.com

import logging

from odoo import api, fields, models
from odoo.exceptions import ValidationError

from .. import onvopay

_logger = logging.getLogger(__name__)


class OnvopayCardPaymentTransaction(models.Model):
    _inherit = "payment.transaction"

    onvopaycard_txnid = fields.Char("ID Transacción Tarjeta")
    onvopaycard_txcurrency = fields.Char("Moneda Tarjeta")

    def _send_payment_request(self):
        if self.provider_code != "onvopaycard":
            return super()._send_payment_request()
        self._onvo_charge(self.token_id.provider_ref)

    def _onvo_charge(self, method):
        self.ensure_one()
        if not self.is_live or not self.provider_id.is_live:
            raise ValidationError(self.env._("Live ONVO transactions are disabled."))
        key = self.provider_id.onvopaycard_secret_key
        intent = onvopay.ApiOnvopayCard._crear_intencion_pago(
            key, self.amount, self.currency_id.name, self.reference
        )
        if intent.get("status") == "requires_payment_method":
            intent = onvopay.ApiOnvopayCard._confirmar_intencion_pago(key, intent["id"], method)
        self._record_onvo(intent)

    def _record_onvo(self, intent):
        # Keep the queue free of customer and payment instrument details.
        data = {key: intent.get(key) for key in ("id", "amount", "currency", "status")}
        if data["status"] == "requires_payment_method" and any(
            charge.get("status") == "pending" for charge in intent.get("charges") or []
        ):
            data["status"] = "pending"
        self._record(data)

    def _set_error(self, state_message, extra_allowed_states=()):
        updated = super()._set_error(state_message, extra_allowed_states)
        for tx in updated.filtered(lambda t: t.provider_code == "onvopaycard" and t.operation == "offline"):
            provider = tx.provider_id
            for invoice in tx.invoice_ids:
                invoice.auto_pay_failed = fields.Datetime.now()
                if invoice.auto_pay_attempts >= provider.auto_pay_retries:
                    if provider.onvopaycard_enviar_mensaje_fallido and provider.pay_fail_mail_template_id:
                        provider.pay_fail_mail_template_id.send_mail(invoice.id)
                elif provider.onvopaycard_enviar_mensaje_reintento and provider.pay_retry_mail_template_id:
                    provider.pay_retry_mail_template_id.send_mail(invoice.id)
        return updated

    def _apply_updates(self, payment_data):
        if self.provider_code != "onvopaycard":
            return super()._apply_updates(payment_data)
        self.provider_reference = self.onvopaycard_txnid = payment_data.get("id")
        self.onvopaycard_txcurrency = self.currency_id.name
        status = payment_data.get("status")
        if status == "succeeded" and self.provider_reference:
            self._set_done()
        elif status == "pending":
            self._set_pending()
        else:
            self._set_error(self.env._("Pago declinado"))

    def _extract_amount_data(self, payment_data):
        if self.provider_code != "onvopaycard":
            return super()._extract_amount_data(payment_data)
        return {
            "amount": (payment_data.get("amount") or 0) / 100,
            "currency_code": (payment_data.get("currency") or "").upper(),
        }

    @api.model
    def _onvopaycard_process(self):
        for tx in self.search(
            [
                ("provider_code", "=", "onvopaycard"),
                ("state", "=", "pending"),
                ("onvopaycard_txnid", "!=", False),
            ]
        ).try_lock_for_update():
            result = onvopay.ApiOnvopayCard._consultar_intencion_pago(
                tx.provider_id.onvopaycard_secret_key, tx.onvopaycard_txnid
            )
            if result.get("id") == tx.onvopaycard_txnid:
                tx._record_onvo(result)
