from odoo import fields, models


class StockLot(models.Model):
    _inherit = 'stock.lot'
    _description = 'Lot/Serial'

    contract_wp_id = fields.Char(
        string='Contrato'
    )
    is_damaged = fields.Boolean(
        string='Está dañado'
    )
