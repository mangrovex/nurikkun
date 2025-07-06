# Copyright 2025 Manexware S.A.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import fields, models


class CableCaribeTaxes(models.Model):
    _name = "cc.isp.taxes"
    _inherit = ['mail.thread']
    _description = "Caribe 911 Cruz Roja"

    name = fields.Char(string='Nombre')
    percent = fields.Float(
        string='%',
        required=False)