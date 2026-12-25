from odoo import api, models


class AccountMoveSend(models.AbstractModel):
    _inherit = 'account.move.send'

    @api.model
    def _get_invoice_extra_attachments(self, move):
        attachments = super()._get_invoice_extra_attachments(move)
        if not move.number_electronic:
            return attachments
        move.check_access('read')
        return attachments | self.env['ir.attachment'].search([
            ('res_model', '=', 'account.move'),
            ('res_id', '=', move.id),
            ('res_field', 'in', ['xml_comprobante', 'xml_respuesta_tributacion']),
        ])
