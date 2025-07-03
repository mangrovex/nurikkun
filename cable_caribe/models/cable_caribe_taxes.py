# Copyright 2025 Manexware S.A.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import fields, models


class CableCaribeTaxes(models.Model):
    _name = "cable.caribe.taxes"
    _inherit = ['mail.thread']
    _description = "Caribe 911 Cruz Roja"

    name = fields.Char()
    percent = fields.Float(
        string='Percent',
        required=False)

    @api.model_create_multi
    def create(self, vals):
        """Create records using provided values."""
        res = super().create(vals)
        return res

    def write(self, vals):
        """Write records using provided values."""
        res = super().write(vals)
        return res

    def unlink(self):
        """Delete records"""
        return super().unlink()