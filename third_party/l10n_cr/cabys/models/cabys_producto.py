# -*- coding: utf-8 -*-
#     info@fakturacion.com
from odoo import models, fields, api
import logging

_logger = logging.getLogger(__name__)


class CabysProducto(models.Model):
    _name = 'cabys.producto'
    _description = 'Catálogo de bienes y servicios (Cabys)'

    name     = fields.Char('Descripción del bien o servicio', readonly=True)
    codigo   = fields.Char('Código Cabys', readonly=True)
    impuesto = fields.Float('Impuesto', digits=(12, 2), readonly=True)

    cabys_categoria8_id = fields.Many2one(comodel_name='cabys.categoria8', string='Categoría 8', readonly=True)
    cabys_categoria7_id = fields.Many2one(related='cabys_categoria8_id.cabys_categoria7_id', string='Categoría 7', readonly=True)
    cabys_categoria6_id = fields.Many2one(related='cabys_categoria7_id.cabys_categoria6_id', string='Categoría 6', readonly=True)
    cabys_categoria5_id = fields.Many2one(related='cabys_categoria6_id.cabys_categoria5_id', string='Categoría 5', readonly=True)
    cabys_categoria4_id = fields.Many2one(related='cabys_categoria5_id.cabys_categoria4_id', string='Categoría 4', readonly=True)
    cabys_categoria3_id = fields.Many2one(related='cabys_categoria4_id.cabys_categoria3_id', string='Categoría 3', readonly=True)
    cabys_categoria2_id = fields.Many2one(related='cabys_categoria3_id.cabys_categoria2_id', string='Categoría 2', readonly=True)
    cabys_categoria1_id = fields.Many2one(related='cabys_categoria2_id.cabys_categoria1_id', string='Categoría 1', readonly=True)

    product_ids = fields.One2many('product.template', 'cabys_product_id', string='Productos con este código')
    category_ids = fields.One2many('product.category', 'cabys_product_id', string='Categorias con este código')

    first_description = fields.Text(
        string='Nota explicativa 1. Incluye'
    )
    second_description = fields.Text(
        string='Nota explicativa 2. Excluye'
    )

    _codigo_uniq = models.Constraint(
        'unique (codigo)',
        'Ya existe un registro con el mismo código.',
    )

    _rec_names_search = ['name', 'codigo']

    @api.depends('name', 'codigo', 'cabys_categoria8_id.name', 'cabys_categoria7_id.name',
                 'cabys_categoria6_id.name', 'cabys_categoria5_id.name')
    def _compute_display_name(self):
        for product in self:
            names = (product[f'cabys_categoria{level}_id'].name for level in range(8, 4, -1))
            categories = ' '.join(f'[{name}]' for name in dict.fromkeys(names) if name)
            label = f"{product.codigo or ''} {product.name or ''} {categories}".strip()
            product.display_name = label[:150] + '...' if len(label) > 150 else label
