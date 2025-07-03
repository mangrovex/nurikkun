
import logging
from dateutil.relativedelta import relativedelta

from odoo import models, api, fields

_logger = logging.getLogger(__name__)


MONTHS = [('1', 'Enero'),
          ('2', 'Febrero'),
          ('3', 'Marzo'),
          ('4', 'Abril'),
          ('5', 'Mayo'),
          ('6', 'Junio'),
          ('7', 'Julio'),
          ('8', 'Agosto'),
          ('9', 'Septiembre'),
          ('10', 'Octubre'),
          ('11', 'Noviembre'),
          ('12', 'Diciembre'),
          ('other', 'Días de Uso')]


class AccountMove(models.Model):
    _inherit = 'account.move'

    public_sequence = fields.Char('Id secuencial')
    mensualidad = fields.Selection(
        string='Mensualidad Cliente',
        selection=MONTHS,
        required=False,
        compute='_compute_mensualidad',
        store=True,
        tracking=True
    )
    mensualidad_supplier = fields.Selection(
        string='Mensualidad Proveedor',
        selection=MONTHS,
        required=False,
        tracking=True
    )
    current_month = fields.Boolean(
        string='Mes Actual',
        required=False)
    check_proration = fields.Boolean(string="Prorrateo", default=False, tracking=True)

    @api.depends('invoice_date', 'check_proration','current_month')
    def _compute_mensualidad(self):
        for inv in self:
            if not inv.check_proration:
                inv.update_mensualidad()
            else:
                inv.mensualidad = 'other'

    def api_create_payments(self, request_method, obj_id, param_data):
        invoice_id = param_data['invoice_id']
        payment_date = param_data['payment_date']
        amount = param_data['amount']
        currency = param_data['currency']
        communication = param_data['communication']
        journal = param_data['journal']
        currency_domain = [
            ('name', '=', currency),
            ('active', '=', True),
        ]
        currency_id = self.env.user.company_id.currency_id.filtered_domain(currency_domain)
        journal_id = self.env['account.journal'].search([('code', '=', journal)], limit=1)
        invoice = self.env['account.move'].search([('id', '=', invoice_id)], limit=1)

        payment_vals = self.api_create_payment_vals(payment_date, amount, 'inbound',
                                                    invoice.partner_id.type, communication,
                                                    journal_id, currency_id, invoice.partner_id, invoice.line_ids)

        payments = self.env['account.payment'].create(payment_vals)
        payments.action_post()
        domain = [
            ('parent_state', '=', 'posted'),
            ('account_type', 'in', ('asset_receivable', 'liability_payable')),
            ('reconciled', '=', False),
        ]
        payment_lines = payments.line_ids.filtered_domain(domain)
        lines = invoice.line_ids.filtered_domain(domain)
        (payment_lines + lines).reconcile()
        return payments

    @api.model
    def api_create_payment_vals(self, payment_date, amount, payment_type, partner_type, communication,
                                journal_id, currency_id, partner_id, line_ids):
        payment_method_line_id = self.api_get_payment_method_line(journal_id, payment_type)
        payment_vals = {
            'date': payment_date,
            'amount': amount,
            'payment_type': payment_type,
            'ref': communication,
            'is_internal_transfer': False,
            'journal_id': journal_id.id,
            'currency_id': currency_id.id,
            'partner_id': partner_id.id,
            'partner_bank_id': None,
            'payment_method_line_id': payment_method_line_id.id,
            # 'destination_account_id': line_ids[0].account_id.id,
            # 'write_off_line_vals': [],
        }
        return payment_vals

    @api.model
    def api_get_payment_method_line(self, journal_id, payment_type):
        if journal_id:
            available_payment_method_lines = journal_id._get_available_payment_method_lines(payment_type)
        else:
            available_payment_method_lines = False
        # Select the first available one by default.
        if available_payment_method_lines:
            payment_method_line_id = available_payment_method_lines[0]._origin
        else:
            payment_method_line_id = False
        return payment_method_line_id


    def update_mensualidad(self):
        if self.invoice_date:
            if self.public_sequence:
                if self.current_month:
                    next_month_date = self.invoice_date
                    self.mensualidad = str(next_month_date.month)
                else:
                    next_month_date = self.invoice_date + relativedelta(months=1)
                    self.mensualidad = str(next_month_date.month)
            else:
                next_month_date = self.invoice_date
                self.mensualidad = str(next_month_date.month)
            _logger.info('E-INV CR - Factura: %s , Mensualidad: %s', self.id, self.mensualidad)
        else:
            self.mensualidad = False

    @api.depends('invoice_date','current_month')
    def _compute_mensualidad(self):
        for inv in self:
            inv.update_mensualidad()