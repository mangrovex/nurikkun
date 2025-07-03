import base64
import json
import logging
from datetime import datetime, timedelta

from odoo import fields, models, api

_logger = logging.getLogger(__name__)


class ApiLog(models.Model):
    _inherit = 'mw.api.log'

    @api.model
    def call_clear_logs(self):
        endpoints = self.env["mw.api.custom.endpoint"].sudo(
        ).search([('url', '=', self.name)])

        delete_days_global_config = int(self.env['ir.config_parameter'].sudo(
        ).get_param(key='mw_api.mw_api_log_storage_days'))

        for endpoint in endpoints:
            delete_days_endpoint = int(endpoint.log_expire_days)
            del_date = datetime.now() - timedelta(
                days=(delete_days_endpoint or 1)
            )
            items = self.sudo().search([('create_date', '<', del_date),
                                        ('name', '=', endpoint.url)])
            if items:
                items.unlink()

        del_date_global = datetime.now() - timedelta(
            days=(delete_days_global_config or 1)
        )
        self.sudo().search([('create_date', '<', del_date_global)]).unlink()
