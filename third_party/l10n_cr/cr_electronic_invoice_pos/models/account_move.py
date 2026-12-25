from odoo import models
from odoo.exceptions import UserError

from odoo.addons.cr_electronic_invoice.models import api_facturae


class AccountMove(models.Model):
    _inherit = 'account.move'

    def _post(self, soft=True):
        # POS posts directly through _post. Allocate the fiscal sequence once,
        # in the same transaction as the invoice, and let the FE cron submit it.
        for move in self:
            if (not move.env.context.get("linked_to_pos") or not move.pos_order_ids or move.number_electronic
                    or move.move_type not in ('out_invoice', 'out_refund')
                    or not move.company_id.invoice_is_electronic
                    or move.company_id.frm_ws_ambiente == 'disabled'):
                continue
            document, sequence = move.get_invoice_sequence()
            if not sequence:
                raise UserError(self.env._('Falta la secuencia de facturación electrónica del diario.'))
            key = api_facturae.get_clave_hacienda(
                move, document, sequence, move.journal_id.sucursal, move.journal_id.terminal
            )
            move.write({
                'tipo_documento': document,
                'number_electronic': key['clave'],
                'sequence': key['consecutivo'],
                'name': key['consecutivo'],
            })
        return super()._post(soft=soft)
