import logging
from datetime import datetime, timedelta

from odoo import models

_logger = logging.getLogger(__name__)


class ResCompany(models.Model):
    _inherit = 'res.company'

    def _cron_import_data(self):
        self.get_clients()
        self.get_contracts()

    # --------------------------------CLIENTES-----------------------------------------
    def cu_client(self, data):
        for client in data:
            code = client['id']
            date_format = '%Y-%m-%dT%H:%M:%S'
            wp_created_at = datetime.strptime(client['created_at'].split('.')[0], date_format)
            wp_updated_at = datetime.strptime(client['updated_at'].split('.')[0], date_format)
            vat = client['national_identification_number']
            if vat:
                if not vat.isdigit():
                    vat = 0000000000
            else:
                vat = 0000000000
            values = {
                'wp_id': code,
                'wp_public_id': client['public_id'],
                'wp_custom_id': client['custom_id'],
                'name': client['name'],
                'email': client['email'],
                'street': client['address'],
                'phone': client['phone'],
                'mobile': client['phone_mobile'],
                'wp_kind_person': client['kind_person'],
                'wp_city': client['city'],
                'wp_state': client['state'],
                'wp_details': client['details'],
                'wp_collector_id': client['collector_id'],
                'wp_seller_id': client['seller_id'],
                'wp_neighborhood_id': client['neighborhood_id'],
                'wp_created_at': wp_created_at,
                'wp_updated_at': wp_updated_at,
                'wp_link_mobile_login': client['link_mobile_login'],
                'wp_flag': True,
                'vat': vat
            }
            if client['kind_person'] == 'physical':
                values.update({
                    'identification_id': 1
                })
            if client['kind_person'] == 'juridic':
                values.update({
                    'identification_id': 2
                })
            client_odoo = self.env['res.partner'].search([('wp_id', '=', code)])
            if client_odoo:
                if client_odoo.wp_updated_at != wp_updated_at.strftime('%Y-%m-%d %H:%M:%S'):
                    client_odoo.write(values)
            else:
                self.env['res.partner'].create(values)

    def get_clients(self):
        connector = self.env['wispro.connector'].search([('active', '=', True)])
        params = {}
        result = connector.get_clients(params=params)
        status = result['status']

        today = datetime.now()
        date_cron = today - timedelta(minutes=20)

        params.update({
            'created_at_after': date_cron,
        })
        if status == 200:
            total_pages = result['meta']['pagination']['total_pages']
            current_page = result['meta']['pagination']['current_page']
            for page in range(1, total_pages + 1):
                if page == current_page:
                    self.cu_client(result['data'])
                else:
                    params.update({
                        'page': page
                    })
                    result = connector.get_clients(params=params)
                    if result['status'] == 200:
                        self.cu_client(result['data'])
                    elif status in [400, 401, 402, 404, 412, 500]:
                        _logger.error('{} - {}'.format(result['message'], result['errors']))
                    else:
                        _logger.error('Error desconocido')
        elif status in [400, 401, 402, 404, 412, 500]:
            _logger.error('{} - {}'.format(result['message'], result['errors']))
        else:
            _logger.error('Error desconocido')

    # --------------------------------CONTRATOS-----------------------------------------
    def co_contract(self, data):
        for contract in data:
            code = contract['id']
            date_format = '%Y-%m-%dT%H:%M:%S'
            wp_created_at = datetime.strptime(contract['created_at'].split('.')[0], date_format)
            wp_updated_at = datetime.strptime(contract['updated_at'].split('.')[0], date_format)
            if code:
                # _logger.info('===> %s' % contract)
                contract_state = contract['state']
                address_additional = contract['address_additional_data']
                if address_additional:
                    articles = address_additional.split(',')
                else:
                    articles = ''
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
                    'wp_address_additional_data': articles,
                    'wp_details': contract['details'],
                    'wp_coverage_id': contract['coverage_id'],
                    'wp_node_id': contract['node_id'],
                    'wp_node_name': contract['node_name'],
                    'wp_created_at': wp_created_at,
                    'wp_updated_at': wp_updated_at,
                    'wp_flag': True,
                    'date_start': wp_updated_at.date(),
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
                    contract_line_object = self.env['contract.line']
                    contract_id = self.env['contract.contract'].search(
                        [('name', '=', code), ('active', 'in', [True, False])])
                    if contract_id:
                        pass
                    else:
                        contract_ids = self.env['contract.contract'].create(values)
                        price_base = product_id.list_price
                        price = price_base
                        if len(articles) > 0:
                            for article in articles:
                                if 'IPTV' in article:
                                    product_article_id = self.env['product.template'].search([('wp_id', '=', article)])
                                    price += product_article_id.list_price
                            contract_line_object.create({
                                'contract_id': contract_ids[0].id,
                                'product_id': product_id.id,
                                'name': product_id.name,
                                'quantity': 1,
                                'price_unit': price,
                                'date_start': wp_updated_at.date(),
                                'automatic_price': False
                            })
                        else:
                            contract_line_object.create({
                                'contract_id': contract_ids[0].id,
                                'product_id': product_id.id,
                                'name': product_id.name,
                                'quantity': 1,
                                'price_unit': product_id.list_price,
                                'date_start': wp_updated_at.date(),
                                'automatic_price': False
                            })
                        if len(articles) > 0:
                            for article in articles:
                                tv_box_article = ''
                                quantity = 1
                                if 'TV:' in article:
                                    tv_box = article.split(':')
                                    tv_box_article = tv_box[0]
                                    quantity = tv_box[1]
                                if tv_box_article == 'TV':
                                    product_article_id = self.env['product.template'].search(
                                        [('wp_id', '=', tv_box_article)])
                                    price = product_article_id.list_price
                                    contract_line_object.create({
                                        'contract_id': contract_ids[0].id,
                                        'product_id': product_article_id.id,
                                        'name': product_article_id.name,
                                        'quantity': int(quantity),
                                        'price_unit': price,
                                        'date_start': wp_updated_at.date(),
                                        'automatic_price': False
                                    })
                        product_911_id = self.env['product.template'].search([('wp_id', '=', '911')])
                        if product_911_id:
                            contract_line_object.create({
                                'contract_id': contract_ids[0].id,
                                'product_id': product_911_id.id,
                                'name': product_911_id.name,
                                'quantity': 1,
                                'price_unit': price_base * 0.75 / 100,
                                'date_start': wp_updated_at.date(),
                                'automatic_price': False
                            })
                        product_roja_id = self.env['product.template'].search([('wp_id', '=', 'CRUZ_ROJA')])
                        if product_roja_id:
                            contract_line_object.create({
                                'contract_id': contract_ids[0].id,
                                'product_id': product_roja_id.id,
                                'name': product_roja_id.name,
                                'quantity': 1,
                                'price_unit': price_base * 1 / 100,
                                'date_start': wp_updated_at.date(),
                                'automatic_price': False
                            })
                        if contract_state == 'disabled':
                            contract_ids[0].is_disabled = True
                        else:
                            contract_ids[0].is_disabled = False

                        start_date = wp_updated_at.date()
                        start_date_month = start_date.month
                        start_date_year = start_date.year
                        start_date_day = start_date.day
                        if start_date_month != 12:
                            if start_date_day < 28:
                                next_date = datetime(start_date_year, start_date_month, 28, 00, 00, 00)
                            else:
                                next_date = datetime(start_date_year, start_date_month + 1, 28, 00, 00, 00)
                        else:
                            if start_date_day < 28:
                                next_date = datetime(start_date_year, start_date_month, 28, 00, 00, 00)
                            else:
                                next_date = datetime(start_date_year + 1, 1, 28, 00, 00, 00)
                        contract_ids[0].write({
                            'recurring_next_date': next_date
                        })

    def get_contracts(self, client_id=None):
        connector = self.env['wispro.connector'].search([('active', '=', True)])
        params = {}
        result = connector.get_contracts()
        status = result['status']
        if client_id:
            params.update({
                'client_id_eq': client_id,
            })
        if status == 200:
            total_pages = result['meta']['pagination']['total_pages']
            current_page = result['meta']['pagination']['current_page']
            for page in range(1, total_pages + 1):
                if page == current_page:
                    self.co_contract(result['data'])
                else:
                    params.update({
                        'page': page
                    })
                    result = connector.get_contracts(params=params)
                    if result['status'] == 200:
                        self.co_contract(result['data'])
                    elif status in [400, 401, 402, 404, 412, 500]:
                        _logger.error('{} - {}'.format(result['message'], result['errors']))
                    else:
                        _logger.error('Error desconocido')
        elif status in [400, 401, 402, 404, 412, 500]:
            _logger.error('{} - {}'.format(result['message'], result['errors']))
        else:
            _logger.error('Error desconocido')
