# -*- coding: utf-8 -*-
from odoo import fields, models


class OnvopayPaymentToken(models.Model):
    _inherit = "payment.token"

    autopay = fields.Boolean(string="Cargo automático ONVO", copy=False)
