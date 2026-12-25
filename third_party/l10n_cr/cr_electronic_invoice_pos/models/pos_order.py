from odoo import fields, models
from odoo.exceptions import UserError


class PosOrder(models.Model):
    _inherit = 'pos.order'

    tipo_documento = fields.Selection(related='account_move.tipo_documento', store=True)
    number_electronic = fields.Char(related='account_move.number_electronic', store=True)
    sequence = fields.Char(related='account_move.sequence', store=True)

    def _generate_order_invoice(self):
        self.ensure_one()
        company = self.company_id
        if (self.state == 'paid' and not self.is_singly_invoiced
                and company.invoice_is_electronic and company.frm_ws_ambiente != 'disabled'):
            partner = self.partner_id or self.config_id.default_partner_id
            if not partner:
                raise UserError(self.env._('Seleccione un cliente o configure el cliente de contado.'))
            self.write({'partner_id': partner.id, 'to_invoice': True})
        return super()._generate_order_invoice()

    def _prepare_invoice_vals(self):
        vals = super()._prepare_invoice_vals()
        company = self.company_id
        if not company.invoice_is_electronic or company.frm_ws_ambiente == 'disabled':
            return vals
        if vals['move_type'] == 'out_refund':
            document = 'NC'
        else:
            document = 'FE' if self.partner_id.inscribed and self.partner_id.vat else 'TE'
        methods = self.payment_ids.payment_method_id.account_payment_method_id
        if not methods:
            raise UserError(self.env._('Configure el medio de pago de Hacienda en el punto de venta.'))
        vals.update(tipo_documento=document, payment_methods_id=methods[0].id)
        return vals
