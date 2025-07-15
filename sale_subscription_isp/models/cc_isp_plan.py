# Copyright 2025 Manexware S.A.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import fields, models


class CableCaribePlan(models.Model):
    _name = "cc.isp.plan"
    _inherit = ['mail.thread']
    _description = "Cable Caribe Plan"

    smartolt_id = fields.Integer(string='ID')
    name = fields.Char(string='Nombre')
    speed = fields.Char(string='Velocidad')
    direction = fields.Char(string='Dirección')
    type = fields.Char(string='Tipo')
    amount = fields.Float(
        string='Monto',
        required=False)
    amount_duo = fields.Float(
        string='Monto DUO',
        required=False)
    tv_percent = fields.Float(
        string='% TV',
        required=False)
    sop_percent = fields.Float(
        string='% SOP',
        required=False)
    internet_percent = fields.Float(
        string='% Internet',
        required=False)

    def action_get_profiles(self):
        json_data = self.env.company.get_speed_profiles()
        data = json_data['data']
        for plan in data:
            plan_id = self.env['cc.isp.plan'].search([('smartolt_id', '=', plan['id'])])
            plan['smartolt_id'] = plan['id']
            if plan_id:
                plan_id.write(plan)
            else:
                self.env['cc.isp.plan'].create(plan)
