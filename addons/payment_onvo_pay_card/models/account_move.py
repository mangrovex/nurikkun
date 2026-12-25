# Desarrollado por FacturaOdooCR.com
from datetime import timedelta

from odoo import api, fields, models


class OnvopayAccountMove(models.Model):
    _inherit = "account.move"

    auto_pay_retry_hours = fields.Integer(
        string="Cantidad de horas antes de intentar nuevamente",
        required=False,
        copy=False,
    )

    auto_pay_failed = fields.Datetime(
        string="Último intento fallido",
        required=False,
        copy=False,
    )

    auto_pay_attempts = fields.Integer(
        string="Cantidad intentos de cargo", required=False, copy=False
    )

    def _cargo_automatico(self):
        for invoice in self.try_lock_for_update():
            if (
                invoice.state != "posted"
                or invoice.move_type != "out_invoice"
                or invoice.amount_residual <= 0
                or invoice.currency_id.name not in ("CRC", "USD")
                or not invoice.invoice_date_due
                or invoice.invoice_date_due > fields.Date.context_today(invoice)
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
                and invoice.auto_pay_failed
                + timedelta(hours=provider.auto_pay_retry_hours)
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
            invoice.auto_pay_retry_hours = provider.auto_pay_retry_hours
            invoice.auto_pay_attempts += 1
            tx._charge_with_token()

    @api.model
    def _cron_cargosautomaticos(self):
        self.search(
            [
                ("move_type", "=", "out_invoice"),
                ("state", "=", "posted"),
                ("payment_state", "in", ["not_paid", "partial"]),
                ("partner_id.payment_token_ids.autopay", "=", True),
            ]
        )._cargo_automatico()
