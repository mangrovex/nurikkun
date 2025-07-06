# Copyright 2025 Manexware S.A.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import fields, models


class CableCaribePlan(models.Model):
    _name = "cc.isp.plan"
    _inherit = ['mail.thread']
    _description = "Cable Caribe Plan"

    name = fields.Char(string='Nombre')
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