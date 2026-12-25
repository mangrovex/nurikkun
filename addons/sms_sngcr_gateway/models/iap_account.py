# Copyright 2025 Manexware S.A. (https://www.manexware.com).
# @author Manuel vega Ulloa <manuel.vega@manexware.com>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import fields, models


class IapAccount(models.Model):
    _inherit = "iap.account"

    provider = fields.Selection(
        selection_add=[("sms_sngcr", "SMS SNGCR")],
        ondelete={"sms_sngcr": "set default"},
    )
    sms_sngcr_key = fields.Char(string="SMS Account", groups="base.group_system")
    sms_sngcr_device_id = fields.Integer(string="Device ID")
