from odoo import fields, models

from ..tools.sms_api import SmsSngcrApi


class SmsSms(models.Model):
    _inherit = "sms.sms"

    error_detail = fields.Text(readonly=True)

    def _split_by_api(self):
        account = self.env["iap.account"].get("sms")
        if account.provider == "sms_sngcr":
            yield SmsSngcrApi(self.env, account), self
        else:
            yield from super()._split_by_api()
