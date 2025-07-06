from datetime import datetime

from odoo import fields, models
from odoo.exceptions import UserError


class ResPartner(models.Model):
    _inherit = 'res.partner'

    wp_id = fields.Char(
        string='UUID',
        required=False)
    wp_public_id = fields.Integer(
        string='ID secuencial',
        help='ID secuencial visible por el cliente',
        required=False)
    wp_custom_id = fields.Char(
        string='ID personalizable',
        help='ID personalizable por el cliente (para usar por ej un número de cliente ya existente)',
        required=False)
    wp_kind_person = fields.Char(
        string='Tipo de persona',
        help='Tipo de persona (Física o Jurídica)',
        required=False)
    wp_city = fields.Char(
        string='Ciudad',
        required=False)
    wp_state = fields.Char(
        string='Estado/Provincia',
        required=False)
    wp_details = fields.Char(
        string='Detalles/Observaciones',
        required=False)
    wp_collector_id = fields.Char(
        string='collector',
        required=False)
    wp_seller_id = fields.Char(
        string='seller',
        required=False)
    wp_neighborhood_id = fields.Char(
        string='neighborhood',
        required=False)
    wp_created_at = fields.Char(
        string='Fecha creación',
        required=False)
    wp_updated_at = fields.Char(
        string='Fecha modificación',
        help='Fecha última modificación',
        required=False)
    wp_link_mobile_login = fields.Char(
        string='Link',
        help='Link para login en app "Alerta internet"',
        required=False)
    wp_flag = fields.Boolean(
        string='Importado',
        help='Importado de WISPRO',
        required=False)
    wp_employee = fields.Many2one(
        comodel_name='wispro.employee',
        string='Empleado WP',
        required=False)

    def create_params(self, update):
        params = {}
        if update:
            if self.name:
                params.update({
                    'name': self.name,
                })
        if self.wp_custom_id:
            params.update({
                'custom_id': self.wp_custom_id,
            })
        if self.email:
            params.update({
                'email': self.email,
            })
        if self.street:
            params.update({
                'address': self.street,
            })
        if self.phone:
            params.update({
                'phone': self.phone,
            })
        if self.mobile:
            params.update({
                'phone_mobile': self.mobile,
            })
        if self.wp_kind_person:
            params.update({
                'kind_person': self.wp_kind_person,
            })
        if self.vat:
            params.update({
                'national_identification_number': self.vat,
            })
        if self.city:
            params.update({
                'city': self.city,
            })
        if self.state_id:
            params.update({
                'state': self.state_id.name,
            })
        if self.wp_details:
            params.update({
                'details': self.wp_details,
            })
        if self.wp_custom_id:
            params.update({
                'custom_id': self.wp_custom_id,
            })
        params.update({
            'longitude': self.partner_longitude,
            'latitude': self.partner_latitude,
        })
        return params

    def set_message_error(self, message, errors=None):
        raise UserError('%s %s' % (message, errors))

    def create_wp_client(self):
        if self.wp_id:
            if self.wp_id  == 'NA':
                self._create_wp_client()
            else:
                self.update_wp_client()
        else:
            self._create_wp_client()

    def _create_wp_client(self):
        connector = self.env['wispro.connector'].search([('active', '=', True)])
        client_name = self.name
        params = self.create_params(False)
        result = connector.post_client(client_name=client_name, params=params)
        status = result['status']
        if status == 200:
            self.cu_client(result['data'])
        elif status in [400, 401, 402, 404, 412, 500]:
            self.set_message_error(result['message'], result['errors'])
        else:
            self.set_message_error('Error desconocido', str(status))

    def update_wp_client(self):
        if self.wp_id:
            connector = self.env['wispro.connector'].search([('active', '=', True)])
            client_id = self.wp_id
            params = self.create_params(True)
            result = connector.put_client(client_id=client_id, params=params)
            status = result['status']
            if status == 200:
                self.cu_client(result['data'])
            elif status in [400, 401, 402, 404, 412, 500]:
                self.set_message_error(result['message'])
            else:
                self.set_message_error('Error desconocido', str(status))
        else:
            raise UserError('No existe el usuario en WISPRO')

    def cu_client(self, client):
        code = client['id']
        date_format = '%Y-%m-%dT%H:%M:%S'
        wp_created_at = datetime.strptime(client['created_at'].split('.')[0], date_format)
        wp_updated_at = datetime.strptime(client['updated_at'].split('.')[0], date_format)
        vat = client['national_identification_number']
        if vat:
            if vat.isdigit():
                values = {
                    'wp_id': code,
                    'wp_public_id': client['public_id'],
                    'wp_custom_id': client['custom_id'],
                    'name': client['name'],
                    'email': client['email'],
                    'street': client['street'],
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
                    'wp_link_mobile_login': client['link_mobile_login']
                }
                client_odoo = self.env['res.partner'].search([('vat', '=', vat)])
                if client_odoo:
                    client_odoo.write(values)
                else:
                    self.env['res.partner'].create(values)

    def action_create_order_wp_client(self):
        if self.wp_id:
            return {
                'type': 'ir.actions.act_window',
                'name': 'Ordenes de instalación',
                'res_model': 'wp.installation.order',
                'view_mode': 'form',
                'view_id': self.env.ref('wispro_odoo_connector.wp_installation_order_view_form').id,
                'target': 'new',
                'context': {
                    'default_client_id': self.id,
                    'default_country_id': self.country_id.id,
                    'default_state_id': self.state_id.id,
                    'default_city': self.county_id.name,
                    'default_street': self.street,
                    'default_number': self.street2,
                    'default_latitude': self.partner_latitude,
                    'default_longitude': self.partner_longitude
                }
            }
        else:
            raise UserError('No existe el usuario en WISPRO')
