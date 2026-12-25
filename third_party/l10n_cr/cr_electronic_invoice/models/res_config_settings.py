
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models


class ResConfigSettings(models.TransientModel):
    _description = 'ResConfigSettings'
    _inherit = 'res.config.settings'

    expense_product_id = fields.Many2one(
        comodel_name='product.product',
        company_dependent=True,
        string="Default product for expenses when loading data from XML",
        help="The default product used when loading Costa Rican digital invoice"
    )

    expense_account_id = fields.Many2one(
        comodel_name='account.account',
        company_dependent=True,
        string="Default Expense Account when loading data from XML",
        help="The expense account used when loading Costa Rican digital invoice"
    )

    expense_analytic_account_id = fields.Many2one(
        comodel_name='account.analytic.account',
        company_dependent=True,
        string="Default Analytic Account for expenses when loading data from XML",
        help="The analytic account used when loading Costa Rican digital invoice"
    )

    load_lines = fields.Boolean(
        string='Indicates if invoice lines should be load when loading a Costa Rican Digital Invoice',
        default=True
    )

    @api.model
    def get_values(self):
        values = super().get_values()
        params = self.env['ir.config_parameter'].sudo()
        values['load_lines'] = params.get_bool('load_lines', True)
        for field in ('expense_account_id', 'expense_product_id', 'expense_analytic_account_id'):
            values[field] = params.get_int(field) or False
        return values

    def set_values(self):
        super().set_values()
        params = self.env['ir.config_parameter'].sudo()
        params.set_bool('load_lines', self.load_lines)
        for field in ('expense_account_id', 'expense_product_id', 'expense_analytic_account_id'):
            params.set_int(field, self[field].id or None)
