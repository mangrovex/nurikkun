# -*- coding: utf-8 -*-

import logging

from odoo import api, fields, models
from odoo.exceptions import ValidationError

from odoo.addons.payment import utils as payment_utils

_logger = logging.getLogger(__name__)


class OnvopayCardPaymentTransaction(models.Model):
    _name = "payment.transaction"
    _inherit = ["payment.transaction", "onvo.checkout.mixin"]

    onvo_checked_at = fields.Datetime(copy=False, readonly=True)
    _onvo_session_unique = models.Constraint(
        "UNIQUE(onvo_session_id)", "Duplicate ONVO session."
    )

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

    def _get_specific_rendering_values(self, processing_values):
        if self.provider_code != "onvopaycard":
            return super()._get_specific_rendering_values(processing_values)
        self._ensure_provider_is_active()
        provider = self.provider_id
        if self.state != "draft":
            raise ValidationError(
                self.env._("This transaction already has a checkout.")
            )
        if self.is_live != provider.is_live or not provider.onvopaycard_webhook_secret:
            raise ValidationError(
                self.env._("Check the ONVO mode and webhook configuration.")
            )
        currency = self.currency_id.name
        url = self.with_context(payment_safe_write=True)._onvo_start_session(
            provider._onvo_client(),
            self.reference,
            self.amount,
            currency,
            provider._onvo_methods(currency, self.payment_method_id),
            provider.get_base_url(),
        )
        # A rolled-back session is never returned to the browser.
        return {
            "api_url": url,
            "http_method": "get",
            "url_params": payment_utils.extract_url_params(url),
        }

    def _onvo_sync(self):
        self.ensure_one()
        if self.provider_code != "onvopaycard" or self.state not in (
            "draft",
            "pending",
        ):
            return
        if self.env["payment.data"].search_count([("transaction_id", "=", self.id)]):
            return
        if not self.provider_id.active or self.is_live != self.provider_id.is_live:
            raise ValidationError(self.env._("ONVO provider mode changed."))
        result = self._onvo_session_status(
            self.provider_id._onvo_client(),
            self.amount,
            self.currency_id.name,
            intent_id=self.onvopaycard_txnid,
        )
        if result:
            self._record_onvo(result)

    @api.model
    def _onvopaycard_process(self):
        # Rotate the batch so abandoned sessions cannot block more recent payments.
        transactions = self.search(
            [
                ("provider_code", "=", "onvopaycard"),
                ("provider_id.active", "=", True),
                ("state", "in", ["draft", "pending"]),
                "|",
                ("onvo_session_id", "!=", False),
                ("onvopaycard_txnid", "!=", False),
            ],
            order="onvo_checked_at ASC NULLS FIRST, id",
            limit=20,
        )
        for tx in transactions.try_lock_for_update():
            tx.with_context(
                payment_safe_write=True
            ).onvo_checked_at = fields.Datetime.now()
            try:
                tx._onvo_sync()
            except ValidationError:
                _logger.warning("ONVO verification deferred for transaction %s", tx.id)
