from odoo import fields, models


class NewModule(models.Model):
    _inherit = 'product.template'

    wp_id = fields.Char(
        string='UUID',
        required=False)
    wp_public_id = fields.Integer(
        string='Public Id',
        required=False)
    wp_cir = fields.Char(
        string='CIR',
        required=False)
    wp_ceil_down_kbps = fields.Integer(
        string='Ceil down kbps',
        required=False)
    wp_ceil_up_kbps = fields.Integer(
        string='Ceil up Kbps',
        required=False)
    wp_frequency_in_months = fields.Integer(
        string='Frecuencia de facturación (meses)',
        required=False)
    wp_contracts_count = fields.Integer(
        string='Cantidad de contratos',
        required=False)
    wp_created_at = fields.Datetime(
        string='Fecha de creación',
        required=False)
    wp_updated_at = fields.Datetime(
        string='Fecha de modificación',
        required=False)
    wp_flag = fields.Boolean(
        string='Importado',
        help='Importado de WISPRO',
        required=False)
