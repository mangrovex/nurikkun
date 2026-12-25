# -*- coding: utf-8 -*-
from odoo import fields, models


class OnvopayPaymentToken(models.Model):
    _inherit = "payment.token"

    save_token = fields.Selection(related="provider_id.save_token", required=False)

    autopay = fields.Boolean(string="Cargo Automático", required=False)
