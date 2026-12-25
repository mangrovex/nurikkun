from odoo import models


class AccountMove(models.Model):
    _inherit = "account.move"

    def _invoice_paid_hook(self):
        result = super()._invoice_paid_hook()
        orders = self.filtered(
            lambda move: move.move_type == "out_invoice"
        ).invoice_line_ids.sale_line_ids.order_id
        for order in orders.filtered(
            lambda order: order.plan_flag and order.is_subscription and not order.fsm_task_id
        ):
            order._create_installation_task()
        return result
