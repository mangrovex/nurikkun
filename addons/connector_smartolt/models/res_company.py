from odoo import fields, models


class ResCompany(models.Model):
    _inherit = "res.company"

    smartolt_url = fields.Char(string="SmartOLT URL")
    smartolt_api_key = fields.Char(string="SmartOLT API key", groups="base.group_system")

    def _get_smartolt_token(self):
        self.ensure_one()
        return {"api_key": self.smartolt_api_key, "url": self.smartolt_url}
