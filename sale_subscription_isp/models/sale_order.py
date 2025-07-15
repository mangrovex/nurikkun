# Copyright 2025 Manexware S.A.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import fields, models


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    quintil_flag = fields.Boolean(
        string='Tiene quintil?',
        required=False)
    quintil_id = fields.Many2one(
        comodel_name='cc.isp.quintil',
        string='Quintil',
        required=False)
    plan_flag = fields.Boolean(
        string='Es un plan?',
        required=False)
    plan_isp_id = fields.Many2one(
        comodel_name='cc.isp.plan',
        string='Plan',
        required=False)
    plan_type = fields.Selection(
        string='Plan_type',
        selection=[('simple', 'Simple'),
                   ('duo', 'DUO'), ],
        default='duo',
        required=False, )

    activated = fields.Boolean(string="Servicio Activado", default=False)

    def action_activate_service(self):
        for sub in self:
            if sub.subscription_state == 'progress' and not sub.activated and sub.invoice_status == 'upselling':
                # Suponemos que SmartOLT requiere ID de cliente y producto
                self.env['smartolt.api'].activate_onu(sub.partner_id, sub.recurring_invoice_line_ids.product_id)
                sub.activated = True

    def action_suspend_service(self):
        for sub in self:
            if sub.activated and sub.invoice_status == 'to_invoice':
                self.env['smartolt.api'].suspend_onu(sub.partner_id)
                sub.activated = False

    def action_create_order_line(self):
        for rec in self:
            rec.order_line = [(5, 0, 0)]
            if rec.plan_flag:
                if rec.plan_type == 'simple':
                    plan_amount = rec.plan_isp_id.amount
                    product_id = self.env['product.product'].search([('default_code', '=', 'simple')])
                else:
                    plan_amount = rec.plan_isp_id.amount_duo
                    product_id = self.env['product.product'].search([('default_code', '=', 'duo')])
                if rec.quintil_flag:
                    quintil = rec.quintil_id.amount
                else:
                    quintil = 0.00
                tax_product = 1 + (product_id.taxes_id[0].amount / 100)
                tv_amount = plan_amount * rec.plan_isp_id.tv_percent / 100 / tax_product
                sop_amount = plan_amount * rec.plan_isp_id.sop_percent / 100 / tax_product
                internet_amount = ((plan_amount * rec.plan_isp_id.internet_percent / 100) / tax_product) - quintil
                taxes_CR = self.env['cc.isp.taxes'].search([('name', '=', 'CRUZ ROJA')])
                taxes_911 = self.env['cc.isp.taxes'].search([('name', '=', '911')])
                nine_one_one_amount = internet_amount * taxes_911.percent / 100
                cruz_roja_amount = internet_amount * taxes_CR.percent / 100
                price_unit = tv_amount + sop_amount + internet_amount
                data = {
                    'product_id': product_id.id,
                    'name': product_id.name,
                    'order_id': rec.id,
                    'product_uom_qty': 1,
                    'product_uom': product_id.uom_id.id,
                    'price_unit': price_unit,
                    'display_type': None
                }
                new_line = self.env['sale.order.line'].sudo().create(data)
                rec.order_line += new_line

                # product_911 = self.env['product.product'].search([('default_code', '=', '911')])
                # data_911_insurance = {
                #     'name': "{}".format('911'),
                #     'order_id': rec.id,
                #     'product_id': product_911.id,
                #     'product_uom_qty': 1,
                #     'product_uom': product_911.uom_id.id,
                #     'price_unit': nine_one_one_amount,
                #     'tax_id': [(6, 0, product_911.taxes_id.ids)],
                #     'display_type': None
                # }
                # new_line = self.env['sale.order.line'].sudo().create(data_911_insurance)
                # rec.order_line += new_line
                #
                # product_cr = self.env['product.product'].search([('default_code', '=', 'cruz_roja')])
                # data_cr_insurance = {
                #     'name': "{}".format('CRUZ ROJA'),
                #     'order_id': rec.id,
                #     'product_id': product_cr.id,
                #     'product_uom_qty': 1,
                #     'product_uom': product_cr.uom_id.id,
                #     'price_unit': cruz_roja_amount,
                #     'tax_id': [(6, 0, product_cr.taxes_id.ids)],
                #     'display_type': None
                # }
                # new_line = self.env['sale.order.line'].sudo().create(data_cr_insurance)
                # rec.order_line += new_line

                rec.order_line[0].price_unit = price_unit
                # rec.order_line[1].price_unit = nine_one_one_amount
                # rec.order_line[2].price_unit = cruz_roja_amount
