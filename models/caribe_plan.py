# Copyright 2025 Manexware S.A.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import fields, models


class CaribePlan(models.Model):
    _name = "caribe.plan"
    _inherit = ['mail.thread']
    _description = "Caribe Plan"  # TODO

    name = fields.Char()
    amount = fields.Float(
        string='Amount',
        required=False)
    amount_duo = fields.Float(
        string='Amount DUO',
        required=False)
    tv_percent = fields.Float(
        string='TV percent',
        required=False)
    sop_percent = fields.Float(
        string='SOP percent',
        required=False)
    internet_percent = fields.Float(
        string='Internet percent',
        required=False)
