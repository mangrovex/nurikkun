from odoo import fields, models, api


class SmartoltTestWizard(models.TransientModel):
    _name = 'smartolt.test.wizard'
    _description = 'Pruebas SmartOLT'

    name = fields.Char()
    command = fields.Char()

    def action_get_olts(self):
        for wizard in self:
            pass
        return {'type': 'ir.actions.act_window_close'}



