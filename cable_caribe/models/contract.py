
import logging
from collections import defaultdict


from odoo import Command, api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.osv import expression
from odoo.tools.translate import _

_logger = logging.getLogger(__name__)


class ContractContract(models.Model):
    _inherit = "contract.contract"

    parent_contract_id = fields.Many2one(
        "contract.contract",
        string="Contrato padre",
        help="Contrato padre",
        copy=False,
    )
    child_contract_ids = fields.One2many(
        "contract.contract",
        "parent_contract_id",
        string="Contratos hijos",
        help="Contratos hijos",
        copy=False,
    )
    is_disabled = fields.Boolean(string="Disabled", readonly=True, copy=False)
    disabled_date = fields.Date(
        string="Disabled Date",
        readonly=False,
        copy=False,
        tracking=True,
    )
    wp_id = fields.Char(
        string='Wispro Contract ID',
        readonly=True,
        required=False)
    wp_public_id = fields.Char(
        string='ID secuencial',
        help='ID secuencial visible por el cliente',
        readonly=True,
        required=False)
    wp_plan_id = fields.Char(
        string='UUID del plan',
        required=False)
    wp_client_id = fields.Char(
        string='UUID del cliente',
        required=False)
    wp_server_configuration_id = fields.Char(
        string='UUID del servidor (BMU/Mikrotik)',
        required=False)
    wp_state = fields.Selection(
        string='Estado del contrato',
        tracking=True,
        selection=[('enabled', 'enabled'),
                   ('alerted', 'alerted'),
                   ('disabled', 'disabled'),
                   ],
        required=False, )
    wp_ip = fields.Char(
        string='Dirección IP',
        required=False)
    wp_netmask = fields.Char(
        string='Máscara de red',
        required=False)
    wp_mac_address = fields.Char(
        string='Dirección MAC',
        required=False)
    wp_latitude = fields.Char(
        string='Coordenada de Latitud',
        required=False)
    wp_longitude = fields.Char(
        string='Coordenada de Longitud',
        required=False)
    wp_address_street = fields.Char(
        string='Dirección nombre de la calle',
        required=False)
    wp_address_number = fields.Char(
        string='Dirección numeración',
        required=False)
    wp_address_city = fields.Char(
        string='Dirección ciudad',
        required=False)
    wp_address_state = fields.Char(
        string='Dirección Estado/Provincia',
        required=False)
    wp_address_country = fields.Char(
        string='País',
        required=False)
    wp_address_additional_data = fields.Char(
        string='Dirección datos adicionales',
        required=False)
    wp_details = fields.Text(
        string="Detalles/Observaciones",
        required=False)
    wp_coverage_id = fields.Char(
        string='UUID de la cobertura',
        readonly=True,
        required=False)
    wp_node_id = fields.Char(
        string='UUID del nodo',
        readonly=True,
        required=False)
    wp_node_name = fields.Char(
        string='Nombre del nodo',
        readonly=True,
        required=False)
    wp_created_at = fields.Char(
        string='Fecha de creación',
        readonly=True,
        required=False)
    wp_updated_at = fields.Char(
        string='Fecha de última modificación',
        readonly=True,
        required=False)
    wp_flag = fields.Boolean(
        string='Importado',
        help='Importado de WISPRO',
        required=False)
    message_wispro = fields.Text(
        string="Message_wispro",
        required=False)
    trapemn_product_ids = fields.One2many(
        comodel_name='contract.trapemn.line',
        inverse_name='contract_id',
        string='TV Boxs',
        required=False)
    trapemn_message = fields.Char(
        string='Trapemn message',
        required=False)
    trapemn_client = fields.Char(
        string='Nombres',
        required=False)
    trapemn_lastname_1 = fields.Char(
        string='Apellido paterno',
        required=False)
    trapemn_lastname_2 = fields.Char(
        string='Apellido materno',
        required=False)
    trapemn_credentials = fields.Char(
        string='Credenciales TRAPEMN',
        required=False)
    display_name = fields.Char(compute='_compute_display_name')
    other_product_ids = fields.One2many(
        comodel_name='contract.device.line',
        inverse_name='contract_id',
        string='Otros dispositivos',
        required=False)

    def _prepare_recurring_invoices_values(self, date_ref=False):
        """
        This method builds the list of invoices values to create, based on
        the lines to invoice of the contracts in self.
        !!! The date of next invoice (recurring_next_date) is updated here !!!
        :return: list of dictionaries (invoices values)
        """
        invoices_values = []
        for contract in self:
            if contract.parent_contract_id:
                continue
            if not date_ref:
                date_ref = contract.recurring_next_date
            if not date_ref:
                # this use case is possible when recurring_create_invoice is
                # called for a finished contract
                continue
            contract_lines = contract._get_lines_to_invoice(date_ref)
            if not contract_lines:
                continue
            invoice_vals = contract._prepare_invoice(date_ref)
            invoice_vals["invoice_line_ids"] = []
            for line in contract_lines:
                invoice_line_vals = line._prepare_invoice_line()
                if invoice_line_vals:
                    # Allow extension modules to return an empty dictionary for
                    # nullifying line. We should then cleanup certain values.
                    if "company_id" in invoice_line_vals:
                        del invoice_line_vals["company_id"]
                    if "company_currency_id" in invoice_line_vals:
                        del invoice_line_vals["company_currency_id"]
                    invoice_vals["invoice_line_ids"].append(
                        Command.create(invoice_line_vals)
                    )
            for child_contract in contract.child_contract_ids:
                child_contract_lines = child_contract._get_lines_to_invoice(date_ref)
                if not contract_lines:
                    continue
                for line in child_contract_lines:
                    invoice_line_vals = line._prepare_invoice_line()
                    # Allow extension modules to return an empty dictionary for
                    # nullifying line. We should then cleanup certain values.
                    if "company_id" in invoice_line_vals:
                        del invoice_line_vals["company_id"]
                    if "company_currency_id" in invoice_line_vals:
                        del invoice_line_vals["company_currency_id"]
                    invoice_vals["invoice_line_ids"].append(
                        Command.create(invoice_line_vals)
                    )
                child_contract_lines._update_recurring_next_date()

            # Diccionario para acumular las sumas y referencias
            product_sums = defaultdict(lambda: {'price_unit': 0.0, 'product_id': None})

            # Filtrar y procesar
            filtered_lines = []
            for command, flag, line in invoice_vals['invoice_line_ids']:
                name = line.get('name')
                if name in ['911', 'Cruz Roja']:
                    product_sums[name]['price_unit'] += line['price_unit']
                    product_sums[name]['product_id'] = line['product_id']  # Guardar el product_id
                else:
                    filtered_lines.append((command, flag, line))

            # Agregar las líneas combinadas
            for name, data in product_sums.items():
                new_line = {
                    'analytic_distribution': False,
                    'contract_line_id': None,  # Ajustar según necesidad
                    'discount': 0.0,
                    'display_type': 'product',
                    'name': name,
                    'price_unit': data['price_unit'],
                    'product_id': data['product_id'],  # Usar el product_id original
                    'product_uom_id': False,
                    'quantity': 1.0,
                    'sequence': 10  # Ajustar según necesidad
                }
                filtered_lines.append(Command.create(new_line))

            # Actualizar el diccionario
            invoice_vals['invoice_line_ids'] = filtered_lines

            invoices_values.append(invoice_vals)
            # Force the recomputation of journal items
            contract_lines._update_recurring_next_date()
        return invoices_values

    @api.depends('name', 'wp_public_id')  # Specify dependencies
    def _compute_display_name(self):
        for record in self:
            display_name = f"[{record.wp_public_id}] {record.partner_id.name}" if record.wp_public_id else record.name
            record.display_name = display_name

    def set_message_error(self, message, errors=None):
        raise UserError(message)

    def update_wp_contract(self):
        connector = self.env['wispro.connector'].search([('active', '=', True)])
        contract_id = self.wp_id
        result = connector.get_contract_id(contract_id=contract_id)
        status = result['status']
        if status == 200:
            self.co_contract(result['data'])
        elif status in [400, 401, 402, 404, 412, 500]:
            self.set_message_error(result['message'])
        else:
            self.set_message_error(f'Error desconocido Wispro:: actualizar contrato {contract_id}', result['message'])

    def disable_wp_contract(self):
        connector = self.env['wispro.connector'].search([('active', '=', True)])
        contract_id = self.wp_id
        data = {
            'state': 'disabled'
        }
        result = connector.put_contract(contract_id=contract_id, params=data)
        status = result['status']
        if status == 200:
            self.write({
                'wp_state': 'disabled'
            })
            self.env.cr.commit()
            self.trapemn_disabled_client()
        elif status in [400, 401, 402, 404, 412, 500]:
            self.set_message_error(result['message'])
        else:
            self.set_message_error(f'Error desconocido Wispro:: deshabilitar contrato {contract_id}', result['message'])

    def enable_wp_contract(self):
        connector = self.env['wispro.connector'].search([('active', '=', True)])
        contract_id = self.wp_id
        data = {
            'state': 'enabled'
        }
        result = connector.put_contract(contract_id=contract_id, params=data)
        status = result['status']
        if status == 200:
            self.wp_state = 'enabled'
            self.trapemn_enabled_client()
        elif status in [400, 401, 402, 404, 412, 500]:
            self.set_message_error(result['message'])
        else:
            self.set_message_error('Error desconocido enable_wp_contract', ' ')

    def _delete_wp_contract(self):
        connector = self.env['wispro.connector'].search([('active', '=', True)])
        contract_id = self.wp_id
        self.message_wispro = 'Contrato %s borrado' % contract_id
        result = connector.delete_contract(contract_id=contract_id)
        status = result['status']
        if status == 200:
            self.message_wispro = result['message']
        elif status in [400, 401, 402, 404, 412, 500]:
            self.set_message_error(result['message'])
        else:
            self.set_message_error('Error desconocido _delete_wp_contract', ' ')

    def co_contract(self, contract):
        code = contract['id']
        date_format = '%Y-%m-%dT%H:%M:%S'
        wp_updated_at = datetime.strptime(contract['updated_at'].split('.')[0], date_format)
        if code:
            contract_state = contract['state']
            address_additional = contract['address_additional_data']
            if address_additional:
                articles = address_additional.split(',')
            else:
                articles = ''
            company_id = self.env['res.company'].search([('vat', '=', '3101741768')])
            if len(articles) > 0:
                for article in articles:
                    if 'WILCASJI' in article:
                        company_id = self.env['res.company'].search([('vat', '=', '3101512314')])
            articles_old = self.wp_address_additional_data
            values = {
                'wp_id': code,
                'name': code,
                'wp_public_id': contract['public_id'],
                'wp_server_configuration_id': contract['server_configuration_id'],
                'wp_state': contract_state,
                'wp_ip': contract['ip'],
                'wp_netmask': contract['netmask'],
                'wp_mac_address': contract['mac_address'],
                'wp_latitude': contract['latitude'],
                'wp_longitude': contract['longitude'],
                'wp_address_street': contract['address_street'],
                'wp_address_number': contract['address_number'],
                'wp_address_city': contract['address_city'],
                'wp_address_state': contract['address_state'],
                'wp_address_country': contract['address_country'],
                'wp_address_additional_data': address_additional,
                'wp_details': contract['details'],
                'wp_coverage_id': contract['coverage_id'],
                'wp_node_id': contract['node_id'],
                'wp_node_name': contract['node_name'],
                'company_id': company_id.id
            }
            wp_client_id = contract['client_id']
            wp_plan_id = contract['plan_id']
            client_id = self.env['res.partner'].search([('wp_id', '=', wp_client_id)])
            product_id = self.env['product.template'].search([('wp_id', '=', wp_plan_id)])
            journal_id = self.env['account.journal'].search([('type', '=', 'sale')])[0]
            if client_id:
                values.update({
                    'partner_id': client_id.id,
                    'journal_id': journal_id.id,
                    'wp_client_id': wp_client_id,
                    'wp_plan_id': wp_plan_id,
                    'recurring_interval': product_id.wp_frequency_in_months
                })
                flag = False
                _logger.info('Update contract: %s' % self.wp_public_id)
                if self.wp_updated_at != wp_updated_at.strftime('%Y-%m-%d %H:%M:%S'):
                    self.write(values)
                    # self.update_contract_lines(articles, product_id)
                    # self.env.cr.commit()
                    flag = True
                if articles_old != address_additional and flag is False:
                    self.write(values)
                self.update_contract_lines(articles, product_id)
                self.env.cr.commit()
                return {
                    'type': 'ir.actions.client',
                    'tag': 'reload',
                }

    def update_contract_lines(self, articles, product_id):
        contract_line_object = self.env['contract.line']
        line_ids = self.contract_line_ids.ids
        if line_ids:
            for line_id in self.contract_line_ids:
                line_id.state = 'canceled'
                line_id.is_canceled = True
            self.env['contract.line'].browse(line_ids).unlink()
            _logger.info(f"Deleted {len(line_ids)} contract lines from contract ID {self.wp_public_id}.")
        else:
            _logger.info("No contract lines found to delete.")

        price_base = product_id.list_price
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
                elif 'TVE:' in article:
                    tv_box = article.split(':')
                    tv_box_article = tv_box[0]
                    quantity = tv_box[1]
                if tv_box_article == 'TV':
                    product_article_id = self.env['product.template'].search(
                        [('wp_id', '=', tv_box_article)])
                    price_tv_box = product_article_id.list_price
                    contract_line_object.create({
                        'contract_id': self.id,
                        'product_id': product_article_id.id,
                        'name': product_article_id.name,
                        'quantity': int(quantity),
                        'price_unit': price_tv_box,
                        'automatic_price': False,
                        'sequence': 2
                    })
                elif tv_box_article == 'TVE':
                    product_article_id = self.env['product.template'].search(
                        [('wp_id', '=', tv_box_article)])
                    price_tv_box = product_article_id.list_price
                    contract_line_object.create({
                        'contract_id': self.id,
                        'product_id': product_article_id.id,
                        'name': product_article_id.name,
                        'quantity': int(quantity),
                        'price_unit': price_tv_box,
                        'automatic_price': False,
                        'sequence': 2
                    })
        contract_line_object.create({
            'contract_id': self.id,
            'product_id': product_id.id,
            'name': product_id.name,
            'quantity': 1,
            'price_unit': price,
            'automatic_price': False,
            'sequence': 1
        })
        product_911_id = self.env['product.template'].search([('wp_id', '=', '911')])
        if product_911_id:
            price_unit = round(price_base * 0.75 / 100, 2)
            contract_line_object.create({
                'contract_id': self.id,
                'product_id': product_911_id.id,
                'name': product_911_id.name,
                'quantity': 1,
                'price_unit': price_unit,
                'automatic_price': False
            })
        product_roja_id = self.env['product.template'].search([('wp_id', '=', 'CRUZ_ROJA')])
        if product_roja_id:
            price_unit = round(price_base * 1 / 100, 2)
            contract_line_object.create({
                'contract_id': self.id,
                'product_id': product_roja_id.id,
                'name': product_roja_id.name,
                'quantity': 1,
                'price_unit': price_unit,
                'automatic_price': False
            })

    def _get_related_invoices(self):
        invoices = super(ContractContract, self)._get_related_invoices()
        invoices |= self.env["account.move"].search([("public_sequence", "=", self.wp_public_id)])
        return invoices

    def _recurring_create_invoice(self, date_ref=False):
        moves = super()._recurring_create_invoice(date_ref)
        penalty_product = self.env['product.template'].search([('name', '=', 'MORA')], limit=1)

        for move in moves:
            move.default_payment_method()

            if penalty_product and self.penalty_create_invoice(move):
                val = {
                    'product_id': penalty_product.id,
                    'quantity': 1,
                    'price_unit': penalty_product.list_price,
                    'tax_ids': [(6, 0, penalty_product.taxes_id.ids)],
                    'move_id': move.id,
                    'name': penalty_product.name,
                    'account_id': penalty_product.property_account_income_id.id or penalty_product.categ_id.property_account_income_categ_id.id,
                }
                move.invoice_line_ids.create(val)
        return moves

    def cron_disabled_contract(self):
        # self.update_state_wp_contract()
        today = datetime.today().date()
        contract_ids = self.env['contract.contract'].search([('wp_state', '=', 'enabled')]).sorted(
            key=lambda x: x.wp_public_id)
        for contract_id in contract_ids:
            _logger.info('contract: %s ' % contract_id.wp_public_id)
            invoices = self.env['account.move'].search(
                [('public_sequence', '=', contract_id.wp_public_id), ('state', '=', 'posted'),
                 ('state_tributacion', '=', 'aceptado'),
                 ('payment_state', 'not in', ['paid', 'in_payment', 'reversed', 'invoicing_legacy'])])
            for invoice in invoices:
                if invoice.invoice_date_due < today:
                    _logger.info('Deshabilitando contrato: %s ' % contract_id.wp_public_id)
                    contract_id.disable_wp_contract()

    def penalty_create_invoice(self, invoice):
        invoice_date = invoice.invoice_date
        invoice_date_old = invoice_date - relativedelta(months=1, days=2)
        invoices = self.env['account.move'].search([
            ('public_sequence', '=', invoice.public_sequence),
            ('state', '=', 'posted'),
            ('move_type', '=', 'out_invoice'),
            ('state_tributacion', '=', 'aceptado'),
            ('payment_state', 'not in', ['reversed']),
            ('mensualidad', 'in', ['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']),
            ('invoice_date', '<', invoice_date),  # siempre 28 del mes actual
            ('invoice_date', '>=', invoice_date_old),
        ], limit=1)
        if not invoices:
            return False
        if invoices.payment_state not in ['paid', 'reversed', 'invoicing_legacy']:
            return True
        move_receivable_line = invoices[0].line_ids.filtered(lambda l: l.account_id.account_type == 'asset_receivable')
        for credit_id in move_receivable_line.matched_credit_ids:
            if credit_id.credit_move_id.date > invoice_date.replace(day=15):
                return True
        return False

    def _prepare_invoice(self, date_invoice, journal=None):
        vals = super(ContractContract, self)._prepare_invoice(date_invoice, journal)
        vals.update({
            "public_sequence": self.wp_public_id,
        })
        return vals

    def update_state_wp_contract(self):
        connector = self.env['wispro.connector'].search([('active', '=', True)])
        contract_ids = self.env['contract.contract'].search([('wp_state', '=', 'enabled')]).sorted(
            key=lambda x: x.wp_public_id)
        for contract_id in contract_ids:
            wp_id = contract_id.wp_id
            result = connector.get_contract_id(contract_id=wp_id)
            status = result['status']
            if status == 200:
                contract = result['data']
                code = contract['id']
                if code:
                    _logger.info('contract: %s old state %s new state %s' % (
                        contract_id.wp_public_id, contract_id.wp_state, contract['state']))
                    contract_id.write({
                        'wp_state': contract['state']
                    })
                    self.env.cr.commit()

    def trapemn_disabled_client(self):
        trapemn = self.env['trapemn.connector'].search([('name', '=', 'TRAPEMN')])
        data = {
            "identificador": self.wp_public_id,
            "email": self.partner_id.email,
            "cortarPlan": True
        }
        result = trapemn.post_disable_client(data)
        if result['status'] == 200:
            # for line in self.trapemn_product_ids:
            #     line.trapemn_unlink_macs()
            self.trapemn_message = result['message']
        else:
            self.trapemn_message = result['message']

    def trapemn_enabled_client(self):
        trapemn = self.env['trapemn.connector'].search([('name', '=', 'TRAPEMN')])
        data = {
            "identificador": self.wp_public_id,
            "email": self.partner_id.email
        }
        result = trapemn.post_enable_client(data)
        if result['status'] == 200:
            self.trapemn_message = result['message']
        else:
            self.trapemn_message = result['message']

    def trapemn_delete_client(self):
        trapemn = self.env['trapemn.connector'].search([('name', '=', 'TRAPEMN')])
        data = {
            "identificador": self.wp_public_id,
            "email": self.partner_id.email
        }
        result = trapemn.post_delete_client(data)
        if result['status'] == 200:
            self.trapemn_message = result['message']
        else:
            self.trapemn_message = result['message']

    def trapemn_create_client(self):
        trapemn = self.env['trapemn.connector'].search([('name', '=', 'TRAPEMN')])
        if not self.trapemn_client:
            self.set_names()
        if self.partner_id.vat:
            vat = self.partner_id.vat
            index = len(vat) - 1
            vat2 = vat[:index] + '-' + vat[index:]
        else:
            vat = ''
            vat2 = ''

        data = {
            "root": {
                "usuario": {
                    "nombres": self.trapemn_client,
                    "cedula": vat,
                    "identificador": self.wp_public_id,
                    "correo": self.partner_id.email or '',
                    "appaterno": self.trapemn_lastname_1,
                    "apmaterno": self.trapemn_lastname_2,
                    "telefono": self.partner_id.phone or '',
                    "direccion": {
                        "pais": {
                            "id": "43",
                            "nombre": "CostaRica"
                        },
                        "region": {
                            "id": self.partner_id.state_id.code or '1',
                            "nombre": self.partner_id.state_id.name or '.'
                        },
                        "comuna": {
                            "id": self.partner_id.county_id.code or '1',
                            "nombre": self.partner_id.county_id.name or '.'
                        },
                        "ciudad": {
                            "nombre": self.partner_id.street or ''
                        }
                    }
                }
            }
        }
        result = trapemn.post_register_client(data)
        if result['status'] == 200:
            self.trapemn_message = result['message']
            self.trapemn_credentials = result['credenciales']
        else:
            self.trapemn_message = result['message']

    def set_names(self):
        if self.partner_id:
            ap_names = self.partner_id.name.split(' ')
            length = len(ap_names)
            if length == 3:
                nombres = ap_names[0]
                appaterno = ap_names[1]
                apmaterno = ap_names[2]
            elif length > 3:
                nombres = ap_names[0] + ' ' + ap_names[1]
                appaterno = ap_names[2]
                apmaterno = ap_names[3]
            else:
                nombres = self.partner_id.name
                appaterno = ''
                apmaterno = ''
            self.trapemn_client = nombres
            self.trapemn_lastname_1 = appaterno
            self.trapemn_lastname_2 = apmaterno

    def create_wp_ticket(self):
        pass

    def update_wp_ticket(self):
        pass

    def list_wp_ticket(self):
        pass

    def trapemn_create_macs(self):
        for line in self.trapemn_product_ids:
            line.trapemn_create_macs()

    def assign_macs(self):
        for line in self.other_product_ids:
            line.device_create_macs()