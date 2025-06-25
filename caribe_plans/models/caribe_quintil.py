# Copyright 2025 Manexware S.A.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import fields, models


class CaribeQuintil(models.Model):
    _name = "caribe.quintil"
    _inherit = ['mail.thread']
    _description = "Caribe Quintil"  # TODO

    name = fields.Char()
    amount = fields.Float(
        string='Amount',
        required=False)
