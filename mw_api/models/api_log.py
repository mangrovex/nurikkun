import base64
import json
import logging

from odoo import fields, models, api

_logger = logging.getLogger(__name__)


class ApiLog(models.Model):
    _name = 'mw.api.log'
    _description = 'API log'
    _order = 'create_date DESC'

    name = fields.Char(
        string='URL', )
    json = fields.Text()

    json_file = fields.Binary()

    post = fields.Text()

    post_file = fields.Binary()

    headers = fields.Text()

    error = fields.Text()

    response = fields.Text()

    response_file = fields.Binary()

    ip = fields.Char()

    method = fields.Char()

    code = fields.Char()

    login = fields.Char()

    @staticmethod
    def try_convert2formatted_json(val):
        try:
            val = json.dumps(json.loads(val), indent=2, ensure_ascii=False)
        except Exception as e:
            _logger.debug(e)
        return val

    @api.model_create_multi
    def create(self, vals_list):
        logging_enabled = self.env['ir.config_parameter'].sudo(
        ).get_param(key='mw_api.mw_api_is_log_enabled')

        if logging_enabled:
            lim = int(self.env['ir.config_parameter'].sudo(
            ).get_param(key='mw_api.mw_api_text_log_limit') or 100)
            for vals in vals_list:
                for x in ['json', 'post', 'response']:
                    if not vals.get(x):
                        continue
                    if len(vals.get(x)) <= lim * 1024:
                        vals[x] = self.try_convert2formatted_json(vals.get(x))
                    else:
                        vals[f'{x}_file'] = base64.b64encode(
                            self.try_convert2formatted_json(vals.get(x)))
                        vals[x] = ''
            return super().create(vals_list)
        return None

    def write(self, vals):
        logging_enabled = self.env['ir.config_parameter'].sudo(
        ).get_param(key='mw_api.mw_api_is_log_enabled')

        if logging_enabled:
            lim = int(self.env['ir.config_parameter'].sudo(
            ).get_param(key='mw_api.mw_api_text_log_limit') or 100)
            for x in ['json', 'post', 'response']:
                if not vals.get(x):
                    continue
                if len(vals.get(x)) <= lim * 1024:
                    vals[x] = self.try_convert2formatted_json(vals.get(x))
                else:
                    data = self.try_convert2formatted_json(vals.get(x))
                    data = str.encode(data)
                    vals[f'{x}_file'] = base64.b64encode(data)
                    vals[x] = ''
            return super().write(vals)
        return None
