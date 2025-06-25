# Copyright 2025 Manexware S.A.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import fields, models


class CaribeTaxes(models.Model):
    _name = "caribe.taxes"
    _inherit = ['mail.thread']
    _description = "Caribe 911 Cruz Roja"

    name = fields.Char()
    percent = fields.Float(
        string='Percent',
        required=False)
