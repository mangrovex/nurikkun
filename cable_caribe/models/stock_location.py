from odoo import fields, models


class StockLocation(models.Model):
    _inherit = "stock.location"

    installation_crew_location = fields.Boolean(
        string='Ubicación cuadrilla',
        required=False)
