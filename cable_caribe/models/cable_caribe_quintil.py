# Copyright 2025 Manexware S.A.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import fields, models


class CableCaribeQuintil(models.Model):
    _name = "cable.caribe.quintil"
    _inherit = ['mail.thread']
    _description = "Caribe Quintil"  # TODO

    name = fields.Char()
    amount = fields.Float(
        string='Amount',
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
