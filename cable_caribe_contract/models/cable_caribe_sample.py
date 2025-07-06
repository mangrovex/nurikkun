# -*- coding: utf-8 -*-

from odoo import _,api, fields, models

class CableCaribeSample(models.Model):
    _name = 'cable.caribe.sample'
    _description = 'Sample Model'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    
    name = fields.Char(string='Customer Name', required=True)
    description = fields.Text(string='Information')
    age = fields.Integer(string='Customer Age')
    date = fields.Date(string='Start Date')
    active = fields.Boolean(string='Available', default=True)
    priority = fields.Selection([
        ('0', 'Low'),
        ('1', 'Medium'),
        ('2', 'High'),
        ('3', 'Highest')
    ], string='Preference', default='1')
    state = fields.Selection([
        ('draft', 'Draft'),
        ('confirmed', 'Confirmed'),
        ('done', 'Done')
    ], string='Status', default='draft', tracking=True)

    img = fields.Image(string="Image")
    
    def button_action(self):
        pass
    
    @api.model_create_multi
    def create(self, vals):
        """Create records using provided values."""
        res = super().create(vals)
        return res
    
    def write(self, vals):
        """Write records using provided values."""
        res = super().write(vals)
        return res
    
    def unlink(self):
        """Delete records"""
        return super().unlink()