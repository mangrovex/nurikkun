# Copyright 2025 Manexware S.A.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import fields, models
from odoo.addons.connector_smartolt.models.connection import ConnectionSmartoltApi
from odoo.exceptions import UserError


class SaleOrder(models.Model):
    _inherit = "sale.order"

    quintil_flag = fields.Boolean(string="Tiene quintil?", required=False)
    quintil_id = fields.Many2one(comodel_name="cc.isp.quintil", string="Quintil", required=False)
    plan_flag = fields.Boolean(string="Es un plan?", required=False)
    plan_isp_id = fields.Many2one(comodel_name="cc.isp.plan", string="Plan", required=False)
    plan_type = fields.Selection(
        string="Plan_type",
        selection=[
            ("simple", "Simple"),
            ("duo", "DUO"),
        ],
        default="duo",
        required=False,
    )

    activated = fields.Boolean(string="Servicio Activado", default=False)

    onu_external_id = fields.Char(string="SmartOLT ONU External ID", copy=False)

    def _set_service_status(self, active):
        self.ensure_one()
        self.check_access("write")
        company = self.company_id
        if not self.onu_external_id or not company.smartolt_url or not company.smartolt_api_key:
            raise UserError(self.env._("Configure SmartOLT and the ONU external ID first."))
        client = ConnectionSmartoltApi(company.smartolt_url, company.smartolt_api_key)
        operation = client.enable_onu if active else client.disable_onu
        result = operation(self.onu_external_id)
        if not result.get("status") or result.get("response_code") != "success":
            raise UserError(self.env._("SmartOLT rejected the service change."))
        self.activated = active

    def action_activate_service(self):
        for order in self:
            if order.subscription_state == "3_progress" and not order.activated:
                order._set_service_status(True)

    def action_suspend_service(self):
        for order in self:
            if order.activated and order.invoice_status == "to invoice":
                order._set_service_status(False)

    def action_create_order_line(self):
        for order in self:
            plan = order.plan_isp_id
            if order.state != "draft" or not order.plan_flag or not plan or not order.plan_id:
                raise UserError(self.env._("Select an ISP plan and a subscription period on a draft order."))
            product = self.env["product.product"].search(
                [("default_code", "=", order.plan_type), ("company_id", "in", [False, order.company_id.id])],
                limit=2,
            )
            if len(product) != 1:
                raise UserError(self.env._("Expected one product with reference %s.", order.plan_type))
            amount = plan.amount if order.plan_type == "simple" else plan.amount_duo
            taxes = product.taxes_id.filtered(lambda tax: tax.company_id == order.company_id)
            amount *= (plan.tv_percent + plan.sop_percent + plan.internet_percent) / 100
            if taxes:
                amount = taxes.with_context(force_price_include=True).compute_all(
                    amount, currency=order.currency_id, product=product, partner=order.partner_id
                )["total_excluded"]
            if order.quintil_flag:
                amount -= order.quintil_id.amount
            values = {
                "product_id": product.id,
                "product_uom_qty": 1,
                "product_uom_id": product.uom_id.id,
                "price_unit": amount,
            }
            lines = order.order_line.filtered(lambda line: line.product_id.default_code in ("simple", "duo"))
            if len(lines) > 1:
                raise UserError(self.env._("There is more than one ISP line."))
            command = fields.Command.update(lines.id, values) if lines else fields.Command.create(values)
            order.write({"order_line": [command]})
