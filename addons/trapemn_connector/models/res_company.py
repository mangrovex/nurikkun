from odoo import fields, models


class ResCompany(models.Model):
    """Se adiciona la interfaz con Trapemn"""

    _inherit = "res.company"

    t_active = fields.Boolean(string="Estado")
    t_url = fields.Char()
    t_api_token = fields.Char(groups="base.group_system")
    t_description = fields.Text()
