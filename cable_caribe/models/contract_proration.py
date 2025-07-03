import logging
from datetime import datetime, timedelta, date

from odoo import fields, models, api
from odoo.exceptions import ValidationError

_logger = logging.getLogger(__name__)


class ContractProration(models.Model):
    _name = "contract.proration"
    _description = "Proration"
    _inherit = ['mail.thread', 'mail.activity.mixin', 'analytic.mixin']
    _rec_name = 'contract_number'

    contract_id = fields.Many2one(comodel_name='contract.contract', string='Contrato', required=True)
    contract_number = fields.Char(string="# Contrato", required=False)
    date_contract = fields.Date(string='Fecha contrato', required=False, related='contract_id.date_start')
    partner_id = fields.Many2one('res.partner', string="Cliente", required=False)
    plan = fields.Char(string='Plan', required=False)
    product_id = fields.Many2one('product.template', string='Producto', required=False)
    wp_public_id = fields.Char(string='Public ID', required=False, related='contract_id.wp_public_id')
    proration_days = fields.Integer(string='Días', required=False, compute='calculate_days', store=True, default=0)
    amount_contract = fields.Float(string='Valor mensual', required=False, related='product_id.list_price')
    amount_invoice = fields.Float(string='Valor prorrateo', required=False, compute='amount_invoice_proration',
                                  store=True)
    is_generate = fields.Boolean(string="Factura generada", readonly=False, copy=False, tracking=True, default=False)
    move_id = fields.Many2one('account.move', string='Factura', required=False, tracking=True)
    state_move = fields.Selection(
        related='move_id.state',
        string='Estado factura',
        store=True
    )

    def get_contracts(self, flag=None, day=None):
        if flag:
            today = date(year=2024, month=6, day=15)
        else:
            today = date.today() - timedelta(days=day)

        contracts = self.env['contract.contract'].search([('date_start', '>=', today)])

        proration_contracts = self.env['proration.contract'].search([('contract_id', 'in', contracts.ids)])
        proration_contracts_ids = proration_contracts.mapped('contract_id.id')

        for contract in contracts:
            if contract.id not in proration_contracts_ids:
                product = self.env['product.template'].search([('wp_id', '=', contract.wp_plan_id)], limit=1)
                self.create({
                    'contract_id': contract.id,
                    'contract_number': contract.wp_public_id,
                    'partner_id': contract.partner_id.id,
                    'plan': contract.wp_plan_id,
                    'product_id': product.id if product else False,
                    'is_generate': False
                })

    @api.depends('contract_id')
    def calculate_days(self):
        for record in self:
            create_day = record.date_contract.day
            if create_day in [28, 29, 30, 31]:
                record.proration_days = 0
            else:
                adjusted_days = 30 - create_day
                record.proration_days = adjusted_days

    @api.depends('product_id', 'proration_days', 'amount_contract')
    def amount_invoice_proration(self):
        for record in self:
            if record.proration_days > 0:
                record.amount_invoice = record.amount_contract / 30 * record.proration_days

    def generate_invoice(self):
        if self.is_generate:
            raise ValidationError('La factura ya fue generada para el contrato %s' % self.contract_number)
        if self.amount_invoice > 0 and not self.is_generate and not self.move_id:
            invoice = self.env['account.move'].create({
                'partner_id': self.partner_id.id,
                'invoice_date': datetime.now(),
                'move_type': 'out_invoice',
                'invoice_origin': self.contract_number,
                'date': datetime.now(),
                'public_sequence': self.wp_public_id,
                'check_proration': True,
            })
            invoice_lines = []

            address_additional = self.contract_id.wp_address_additional_data
            if address_additional:
                character_del = ["{", "}", "[", "]", "(", ")"]
                for char in character_del:
                    address_additional = address_additional.replace(char, "")
                articles = address_additional.split(',')
            else:
                articles = ''
            price_base = self.product_id.list_price
            price = price_base
            if len(articles) > 0:
                for article in articles:
                    if 'IPTV' in article:
                        product_article_id = self.env['product.template'].search([('wp_id', '=', article)])
                        price += product_article_id.list_price
                    tv_box_article = ''
                    quantity = 1
                    if 'TV:' in article:
                        tv_box = article.split(':')
                        tv_box_article = tv_box[0]
                        quantity = tv_box[1]
                    if tv_box_article == 'TV':
                        product_article_id = self.env['product.template'].search(
                            [('wp_id', '=', tv_box_article)])
                        price_tv_box = product_article_id.list_price
                        account_article = (product_article_id.property_account_income_id or
                                           product_article_id.categ_id.property_account_income_categ_id or invoice.journal_id.default_account_id)
                        invoice_lines.append(
                            {
                                'product_id': product_article_id.id,
                                'name': product_article_id.name,
                                'account_id': account_article.id,
                                'quantity': quantity,
                                'price_unit': price_tv_box * self.proration_days / 30,
                            }
                        )
            account = (self.product_id.property_account_income_id or
                       self.product_id.categ_id.property_account_income_categ_id or invoice.journal_id.default_account_id)

            invoice_lines.append(
                {
                    'product_id': self.product_id.id,
                    'name': self.product_id.name,
                    'account_id': account.id,
                    'quantity': 1,
                    'price_unit': price * self.proration_days / 30,
                }
            )

            products_to_add = [
                ('911', 0.75 / 100),
                ('CRUZ_ROJA', 1 / 100)
            ]

            for wp_id, percentage in products_to_add:
                product = self.env['product.template'].search([('wp_id', '=', wp_id)], limit=1)
                if product:
                    account = (product.property_account_income_id or
                               product.categ_id.property_account_income_categ_id or invoice.journal_id.default_account_id)

                    invoice_lines.append({
                        'product_id': product.id,
                        'name': product.name,
                        'account_id': account.id,
                        'quantity': 1,
                        'price_unit': (price * self.proration_days / 30) * percentage,
                    })

            for line in invoice_lines:
                self.env['account.move.line'].create({
                    **line,
                    'move_id': invoice.id
                })

            if invoice:
                message_body = "Factura Generada."
                self.move_id = invoice.id
                self.is_generate = True
                self.message_post(body=message_body)
                _logger.info(f'Invoice generated for contract {self.contract_number}')


