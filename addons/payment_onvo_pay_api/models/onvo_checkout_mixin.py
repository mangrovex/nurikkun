from odoo import fields, models
from odoo.exceptions import ValidationError


class OnvoCheckoutMixin(models.AbstractModel):
    """One remote session per local checkout, including temporary test sessions."""

    _name = "onvo.checkout.mixin"
    _description = "ONVO Checkout Session"

    onvo_session_id = fields.Char(copy=False, readonly=True, index="btree_not_null")

    def _onvo_start_session(
        self, client, reference, amount, currency, methods, base_url, **options
    ):
        self.ensure_one()
        if not self.try_lock_for_update() or self.onvo_session_id:
            raise ValidationError(
                self.env._("This transaction already has a checkout.")
            )
        session, url = client.checkout(
            reference, amount, currency, methods, base_url, **options
        )
        self.onvo_session_id = session
        return url

    def _onvo_session_status(self, client, amount, currency, *, intent_id=None):
        self.ensure_one()
        if not self.onvo_session_id and not intent_id:
            raise ValidationError(self.env._("Missing ONVO checkout reference."))
        return client.payment_status(
            amount,
            currency,
            session_id=self.onvo_session_id,
            intent_id=intent_id,
        )
