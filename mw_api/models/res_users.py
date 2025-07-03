import logging

from odoo import fields, models

_logger = logging.getLogger(__name__)


class Users(models.Model):
    _inherit = 'res.users'

    mw_api_token_ids = fields.One2many(
        comodel_name='mw.api.token',
        inverse_name='user_id',
        string='API token',
        required=False)