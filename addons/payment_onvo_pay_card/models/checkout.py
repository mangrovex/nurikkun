import logging

from odoo import api, fields, models
from odoo.exceptions import ValidationError
from odoo.addons.payment import utils as payment_utils
from odoo.addons.payment_onvo_pay_api.client import identifier, minor_units

_logger = logging.getLogger(__name__)


class PaymentTransaction(models.Model):
    _inherit = "payment.transaction"

    onvo_session_id = fields.Char(copy=False, readonly=True, index="btree_not_null")
    onvo_checked_at = fields.Datetime(copy=False, readonly=True)
    _onvo_session_unique = models.Constraint(
        "UNIQUE(onvo_session_id)", "Duplicate ONVO session."
    )

    def _get_specific_rendering_values(self, processing_values):
        if self.provider_code != "onvopaycard":
            return super()._get_specific_rendering_values(processing_values)
        self._ensure_provider_is_active()
        provider = self.provider_id
        if (
            not self.try_lock_for_update()
            or self.state != "draft"
            or self.onvo_session_id
        ):
            raise ValidationError(
                self.env._("This transaction already has a checkout.")
            )
        if self.is_live != provider.is_live or not provider.onvopaycard_webhook_secret:
            raise ValidationError(
                self.env._("Check the ONVO mode and webhook configuration.")
            )
        currency = self.currency_id.name
        session, url = provider._onvo_client().checkout(
            self.reference,
            self.amount,
            currency,
            provider._onvo_methods(currency, self.payment_method_id),
            provider.get_base_url(),
        )
        # A rolled-back session is never returned to the browser.
        self.with_context(payment_safe_write=True).onvo_session_id = session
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
        client = self.provider_id._onvo_client()
        session_id = self.onvo_session_id
        if session_id:
            session = client.session(session_id)
            if session.get("id") != session_id or session.get("mode") != client.mode:
                raise ValidationError(self.env._("Unexpected ONVO checkout session."))
            if (
                session.get("status") == "expired"
                and session.get("paymentStatus") == "unpaid"
            ):
                self._record({"status": "expired", "session": session_id})
                return
            if (
                session.get("status") != "complete"
                or session.get("paymentStatus") != "paid"
            ):
                return
            intent_id = identifier(session.get("paymentIntentId"))
        else:
            intent_id = identifier(self.onvopaycard_txnid)
        intent = client.intent(intent_id)
        if (
            intent.get("id") != intent_id
            or intent.get("mode") != client.mode
            or intent.get("currency") != self.currency_id.name
            or intent.get("amount") != minor_units(self.amount, self.currency_id.name)
        ):
            raise ValidationError(
                self.env._("ONVO payment details do not match this transaction.")
            )
        if session_id and intent.get("status") != "succeeded":
            return
        self._record_onvo(intent)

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
