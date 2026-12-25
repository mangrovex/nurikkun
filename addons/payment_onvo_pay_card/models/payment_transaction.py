# -*- coding: utf-8 -*-

from odoo import fields, models
from odoo.exceptions import ValidationError


class OnvopayCardPaymentTransaction(models.Model):
    _inherit = "payment.transaction"

    onvopaycard_txnid = fields.Char("ID de pago ONVO", copy=False, readonly=True)
    onvopaycard_txcurrency = fields.Char("Moneda ONVO", copy=False, readonly=True)

    def _send_payment_request(self):
        if self.provider_code != "onvopaycard":
            return super()._send_payment_request()
        self._onvo_charge(self.token_id.provider_ref)

    def _onvo_charge(self, method):
        self.ensure_one()
        if not self.is_live or not self.provider_id.is_live:
            raise ValidationError(self.env._("Live ONVO transactions are disabled."))
        result = self.provider_id._onvo_client().charge_token(
            method, self.amount, self.currency_id.name, self.reference
        )
        self._record_onvo(result)

    def _record_onvo(self, intent):
        # Keep the queue free of customer and payment instrument details.
        data = {key: intent.get(key) for key in ("id", "amount", "currency", "status")}
        if data["status"] == "requires_payment_method":
            charges = intent.get("charges") or []
            if any(charge.get("status") == "pending" for charge in charges):
                data["status"] = "pending"
            elif intent.get("lastPaymentError") or any(
                charge.get("status") == "failed" for charge in charges
            ):
                data["status"] = "failed"
        self._record(data)

    def _set_error(self, state_message, extra_allowed_states=()):
        updated = super()._set_error(state_message, extra_allowed_states)
        for tx in updated.filtered(
            lambda t: t.provider_code == "onvopaycard" and t.operation == "offline"
        ):
            provider = tx.provider_id
            for invoice in tx.invoice_ids:
                invoice.auto_pay_failed = fields.Datetime.now()
                if invoice.auto_pay_attempts >= provider.auto_pay_retries:
                    if (
                        provider.onvopaycard_enviar_mensaje_fallido
                        and provider.pay_fail_mail_template_id
                    ):
                        provider.pay_fail_mail_template_id.send_mail(invoice.id)
                elif (
                    provider.onvopaycard_enviar_mensaje_reintento
                    and provider.pay_retry_mail_template_id
                ):
                    provider.pay_retry_mail_template_id.send_mail(invoice.id)
        return updated

    def _apply_updates(self, payment_data):
        if self.provider_code != "onvopaycard":
            return super()._apply_updates(payment_data)
        if payment_data.get("status") == "expired" and self.onvo_session_id:
            self._set_canceled()
            return
        self.provider_reference = self.onvopaycard_txnid = payment_data.get("id")
        self.onvopaycard_txcurrency = self.currency_id.name
        status = payment_data.get("status")
        if status == "succeeded" and self.provider_reference:
            self._set_done()
        elif status in (
            "pending",
            "processing",
            "requires_action",
            "requires_payment_method",
        ):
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
