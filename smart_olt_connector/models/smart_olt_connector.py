import json
import logging

import requests
from requests import exceptions, request as rq, PreparedRequest

from odoo import models, fields, api

_logger = logging.getLogger(__name__)


def set_result():
    return {
        'status': 999,
        'meta': '',
        'data': '',
        'message': 'OK',
        'errors': ''
    }


class SmartOltConnector(models.Model):
    _name = 'smart.olt.connector'
    _description = 'SmartOlt Connector'

    name = fields.Char()
    active = fields.Boolean(
        string='Estado')
    url = fields.Char()
    apiToken = fields.Char()
    description = fields.Text()

    @api.model
    def handle_response(self, result, response):
        if response.status_code == 200:
            try:
                json_data = json.loads(response.content.decode('utf-8'))
                if json_data['status'] == 200:
                    result.update({
                            'status': json_data['status'],
                            'meta': json_data['meta'],
                            'data': json_data['data']
                        })
            except ValueError as e:
                result.update({
                    'message': "Error:  %s" % e
                })
        return result

    def get_plans(self, params=None):
        result = set_result()
        headers = {'Authorization': self.apiToken, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        try:
            url = self.url + 'plans?per_page=80'
            req = PreparedRequest()
            req.prepare_url(url, params)
            data_received = rq(method='GET', url=req.url, data=payload, headers=headers)
            result = self.handle_response(result, data_received)
        except exceptions.HTTPError as e:
            result.update({
                'message': "Failed to establish a new connection: %s" % e
            })
        except exceptions.RequestException:
            result.update({
                'message': "Connection to %s timed out.",
            })
        return result

    def get_plan_id(self, plan_id=None):
        result = set_result()
        headers = {'Authorization': self.apiToken, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        try:
            url = self.url + 'plans/%s' % plan_id
            data_received = rq(method='GET', url=url, headers=headers, data=payload)
            result = self.handle_response(result, data_received)
        except exceptions.HTTPError as e:
            result.update({
                'message': "Failed to establish a new connection: %s" % e
            })
        except exceptions.RequestException:
            result.update({
                'message': "Connection to %s timed out.",
            })
        return result

    def post_plans(self, payload_in):
        result = set_result()
        headers = {'Authorization': self.apiToken, 'Content-Type': 'application/json'}
        payload = json.dumps({payload_in})
        try:
            url = self.url + 'plans'
            data_received = rq('POST', url, headers=headers, data=payload)
            result = self.handle_response(result, data_received)
        except exceptions.HTTPError as e:
            result.update({
                'message': "Failed to establish a new connection: %s" % e
            })
        except exceptions.RequestException:
            result.update({
                'message': "Connection to %s timed out.",
            })
        return result

    def put_plans(self, plan_id, payload_in):
        result = set_result()
        headers = {'Authorization': self.apiToken, 'Content-Type': 'application/json'}
        payload = json.dumps({payload_in})
        try:
            url = self.url + 'plans/%s' % plan_id
            data_received = rq('PUT', url, headers=headers, data=payload)
            result = self.handle_response(result, data_received)
        except exceptions.HTTPError as e:
            result.update({
                'message': "Failed to establish a new connection: %s" % e
            })
        except exceptions.RequestException:
            result.update({
                'message': "Connection to %s timed out.",
            })
        return result

    def delete_plans(self, plan_id):
        result = set_result()
        headers = {'Authorization': self.apiToken, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        try:
            url = self.url + 'plans/%s' % plan_id
            data_received = rq('DELETE', url, headers=headers, data=payload)
            result = self.handle_response(result, data_received)
        except exceptions.HTTPError as e:
            result.update({
                'message': "Failed to establish a new connection: %s" % e
            })
        except exceptions.RequestException:
            result.update({
                'message': "Connection to %s timed out.",
            })
        return result

    def get_clients(self, params=None, company_alias=None):
        result = set_result()
        headers = {'Authorization': self.apiToken, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        try:
            url = self.url + 'clients?custom_id_eq=' + company_alias + '&per_page=80'
            req = PreparedRequest()
            req.prepare_url(url, params)
            data_received = rq('GET', req.url, headers=headers, data=payload)
            result = self.handle_response(result, data_received)
        except exceptions.HTTPError as e:
            result.update({
                'message': "Failed to establish a new connection: %s" % e
            })
        except exceptions.RequestException:
            result.update({
                'message': "Connection to %s timed out.",
            })
        return result

    def get_client_id(self, client_in=None):
        result = set_result()
        headers = {'Authorization': self.apiToken, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        try:
            if client_in:
                url = self.url + 'clients/client_id'
                data_received = rq('GET', url, headers=headers, data=payload)
                result = self.handle_response(result, data_received)
            else:
                result.update({
                    'message': 'Ingresar el ID del cliente'
                })
        except exceptions.HTTPError as e:
            result.update({
                'message': "Failed to establish a new connection: %s" % e
            })
        except exceptions.RequestException:
            result.update({
                'message': "Connection to %s timed out.",
            })
        return result

    def post_client(self, client_name, params=None):
        result = set_result()
        headers = {'Authorization': self.apiToken, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        try:
            url = self.url + 'clients?name=%s' % client_name
            req = PreparedRequest()
            req.prepare_url(url, params)
            data_received = rq('POST', req.url, headers=headers, data=payload)
            result = self.handle_response(result, data_received)
        except exceptions.HTTPError as e:
            result.update({
                'message': "Failed to establish a new connection: %s" % e
            })
        except exceptions.RequestException:
            result.update({
                'message': "Connection to %s timed out.",
            })
        return result

    def put_client(self, client_id, params=None):
        result = set_result()
        headers = {'Authorization': self.apiToken, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        try:
            url = self.url + 'clients/%s' % client_id
            req = PreparedRequest()
            req.prepare_url(url, params)
            data_received = rq('PUT', req.url, headers=headers, data=payload)
            result = self.handle_response(result, data_received)
        except exceptions.HTTPError as e:
            result.update({
                'message': "Failed to establish a new connection: %s" % e
            })
        except exceptions.RequestException:
            result.update({
                'message': "Connection to %s timed out.",
            })
        return result

    def delete_client(self, plan_id, params=None):
        result = set_result()
        headers = {'Authorization': self.apiToken, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        try:
            url = self.url + 'clients/%s' % plan_id
            req = PreparedRequest()
            req.prepare_url(url, params)
            data_received = rq('DELETE', req.url, headers=headers, data=payload)
            result = self.handle_response(result, data_received)
        except exceptions.HTTPError as e:
            result.update({
                'message': "Failed to establish a new connection: %s" % e
            })
        except exceptions.RequestException:
            result.update({
                'message': "Connection to %s timed out.",
            })
        return result

    def get_contracts(self, params=None):
        result = set_result()
        headers = {'Authorization': self.apiToken, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        try:
            url = self.url + 'contracts?per_page=80'
            req = PreparedRequest()
            req.prepare_url(url, params)
            data_received = rq('GET', req.url, headers=headers, data=payload)
            result = self.handle_response(result, data_received)
        except exceptions.HTTPError as e:
            result.update({
                'message': "Failed to establish a new connection: %s" % e
            })
        except exceptions.RequestException:
            result.update({
                'message': "Connection to %s timed out.",
            })
        return result

    def get_contract_id(self, contract_id):
        result = set_result()
        headers = {'Authorization': self.apiToken, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        try:
            url = self.url + 'contracts/%s' % contract_id
            data_received = rq('GET', url, headers=headers, data=payload)
            result = self.handle_response(result, data_received)
        except exceptions.HTTPError as e:
            result.update({
                'message': "Failed to establish a new connection: %s" % e
            })
        except exceptions.RequestException:
            result.update({
                'message': "Connection to %s timed out.",
            })
        return result

    def post_contract(self, params):
        result = set_result()
        headers = {'Authorization': self.apiToken, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        try:
            url = self.url + 'contracts'
            req = PreparedRequest()
            req.prepare_url(url, params)
            data_received = rq('GET', req.url, headers=headers, data=payload)
            result = self.handle_response(result, data_received)
        except exceptions.HTTPError as e:
            result.update({
                'message': "Failed to establish a new connection: %s" % e
            })
        except exceptions.RequestException:
            result.update({
                'message': "Connection to %s timed out.",
            })
        return result

    def put_contract(self, contract_id, params):
        result = set_result()
        headers = {'Authorization': self.apiToken, 'Content-Type': 'application/json'}
        payload = json.dumps(params)
        try:
            url = self.url + 'contracts/%s' % contract_id
            req = PreparedRequest()
            req.prepare_url(url, params)
            data_received = rq('PUT', req.url, headers=headers, data=payload)
            result = self.handle_response(result, data_received)
        except exceptions.HTTPError as e:
            result.update({
                'message': "Failed to establish a new connection: %s" % e
            })
        except exceptions.RequestException:
            result.update({
                'message': "Connection to %s timed out.",
            })
        return result

    def delete_contract(self, contract_id):
        result = set_result()
        headers = {'Authorization': self.apiToken, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        try:
            url = self.url + 'contracts/%s' % contract_id
            data_received = rq('DELETE', url, headers=headers, data=payload)
            result = self.handle_response(result, data_received)
        except exceptions.HTTPError as e:
            result.update({
                'message': "Failed to establish a new connection: %s" % e
            })
        except exceptions.RequestException:
            result.update({
                'message': "Connection to %s timed out.",
            })
        return result

    def last_month_stats(self, contract_id):
        result = set_result()
        headers = {'Authorization': self.apiToken, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        try:
            url = self.url + 'contracts/%s/last_month_stats' % contract_id
            data_received = rq('GET', url, headers=headers, data=payload)
            result = self.handle_response(result, data_received)
        except exceptions.HTTPError as e:
            result.update({
                'message': "Failed to establish a new connection: %s" % e
            })
        except exceptions.RequestException:
            result.update({
                'message': "Connection to %s timed out.",
            })
        return result

    def get_installations_orders(self, params=None):
        result = set_result()
        headers = {'Authorization': self.apiToken, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        try:
            url = self.url + 'installation_orders?per_page=80'
            req = PreparedRequest()
            req.prepare_url(url, params)
            data_received = rq('GET', req.url, headers=headers, data=payload)
            result = self.handle_response(result, data_received)
        except exceptions.HTTPError as e:
            result.update({
                'message': "Failed to establish a new connection: %s" % e
            })
        except exceptions.RequestException:
            result.update({
                'message': "Connection to %s timed out.",
            })
        return result

    def get_installations_orders_by_id(self, order_id):
        result = set_result()
        headers = {'Authorization': self.apiToken, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        try:
            url = self.url + 'installation_orders/%s' % order_id
            data_received = rq('GET', url, headers=headers, data=payload)
            result = self.handle_response(result, data_received)
        except exceptions.HTTPError as e:
            result.update({
                'message': "Failed to establish a new connection: %s" % e
            })
        except exceptions.RequestException:
            result.update({
                'message': "Connection to %s timed out.",
            })
        return result

    def put_installations_orders(self, order_id):
        result = set_result()
        headers = {'Authorization': self.apiToken, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        try:
            url = self.url + 'installation_orders/%s' % order_id
            data_received = rq('PUT', url, headers=headers, data=payload)
            result = self.handle_response(result, data_received)
        except exceptions.HTTPError as e:
            result.update({
                'message': "Failed to establish a new connection: %s" % e
            })
        except exceptions.RequestException:
            result.update({
                'message': "Connection to %s timed out.",
            })
        return result

    def post_installations_orders(self, data):
        result = set_result()
        headers = {'Authorization': self.apiToken, 'Content-Type': 'application/json'}
        payload = json.dumps(data)
        try:
            url = self.url + 'installation_orders'
            data_received = rq('POST', url, headers=headers, data=payload)
            result = self.handle_response(result, data_received)
        except exceptions.HTTPError as e:
            result.update({
                'message': "Failed to establish a new connection: %s" % e
            })
        except exceptions.RequestException:
            result.update({
                'message': "Connection to %s timed out.",
            })
        return result

    def patch_installations_orders(self, data, order_id):
        result = set_result()
        headers = {'Authorization': self.apiToken, 'Content-Type': 'application/json'}
        payload = json.dumps({data})
        try:
            url = self.url + 'installation_orders/%s/reject' % order_id
            data_received = rq('PATCH', url, headers=headers, data=payload)
            result = self.handle_response(result, data_received)
        except exceptions.HTTPError as e:
            result.update({
                'message': "Failed to establish a new connection: %s" % e
            })
        except exceptions.RequestException:
            result.update({
                'message': "Connection to %s timed out.",
            })
        return result

    def order_assing(self, data, order_id):
        result = set_result()
        headers = {'Authorization': self.apiToken, 'Content-Type': 'application/json'}
        payload = json.dumps({data})
        try:
            url = self.url + 'installation_orders/%s/assing' % order_id
            data_received = rq('PATCH', url, headers=headers, data=payload)
            result = self.handle_response(result, data_received)
        except exceptions.HTTPError as e:
            result.update({
                'message': "Failed to establish a new connection: %s" % e
            })
        except exceptions.RequestException:
            result.update({
                'message': "Connection to %s timed out.",
            })
        return result

    def order_approve(self, order_id):
        result = set_result()
        headers = {'Authorization': self.apiToken, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        try:
            url = self.url + 'installation_orders/%s/approve' % order_id
            data_received = rq('PATCH', url, headers=headers, data=payload)
            result = self.handle_response(result, data_received)
        except exceptions.HTTPError as e:
            result.update({
                'message': "Failed to establish a new connection: %s" % e
            })
        except exceptions.RequestException:
            result.update({
                'message': "Connection to %s timed out.",
            })
        return result

    def order_reject(self, order_id):
        result = set_result()
        headers = {'Authorization': self.apiToken, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        try:
            url = self.url + '%s/reject' % order_id
            data_received = rq('PATCH', url, headers=headers, data=payload)
            result = self.handle_response(result, data_received)
        except exceptions.HTTPError as e:
            result.update({
                'message': "Failed to establish a new connection: %s" % e
            })
        except exceptions.RequestException:
            result.update({
                'message': "Connection to %s timed out.",
            })
        return result

    def order_reschedule(self, order_id):
        result = set_result()
        headers = {'Authorization': self.apiToken, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        try:
            url = self.url + 'installation_orders/%s/reschedule' % order_id
            data_received = rq('PATCH', url, headers=headers, data=payload)
            result = self.handle_response(result, data_received)
        except exceptions.HTTPError as e:
            result.update({
                'message': "Failed to establish a new connection: %s" % e
            })
        except exceptions.RequestException:
            result.update({
                'message': "Connection to %s timed out.",
            })
        return result

    def order_to_review(self, order_id):
        result = set_result()
        headers = {'Authorization': self.apiToken, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        try:
            url = self.url + 'installation_orders/%s/to_review' % order_id
            data_received = rq('PATCH', url, headers=headers, data=payload)
            result = self.handle_response(result, data_received)
        except exceptions.HTTPError as e:
            result.update({
                'message': "Failed to establish a new connection: %s" % e
            })
        except exceptions.RequestException:
            result.update({
                'message': "Connection to %s timed out.",
            })
        return result

    def order_finalize(self, order_id):
        result = set_result()
        headers = {'Authorization': self.apiToken, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        try:
            url = self.url + 'installation_orders/%s/finalize' % order_id
            data_received = rq('PATCH', url, headers=headers, data=payload)
            result = self.handle_response(result, data_received)
        except exceptions.HTTPError as e:
            result.update({
                'message': "Failed to establish a new connection: %s" % e
            })
        except exceptions.RequestException:
            result.update({
                'message': "Connection to %s timed out.",
            })
        return result

    def get_wp_nodes(self, params=None):
        result = set_result()
        headers = {'Authorization': self.apiToken, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        try:
            url = self.url + 'nodes'
            req = PreparedRequest()
            req.prepare_url(url, params)
            data_received = rq('GET', req.url, headers=headers, data=payload)
            result = self.handle_response(result, data_received)
        except exceptions.HTTPError as e:
            result.update({
                'message': "Failed to establish a new connection: %s" % e
            })
        except exceptions.RequestException:
            result.update({
                'message': "Connection to %s timed out.",
            })
        return result

    def get_wp_naps(self, params=None):
        result = set_result()
        headers = {'Authorization': self.apiToken, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        try:
            url = self.url + 'naps'
            req = PreparedRequest()
            req.prepare_url(url, params)
            data_received = rq('GET', req.url, headers=headers, data=payload)
            result = self.handle_response(result, data_received)
        except exceptions.HTTPError as e:
            result.update({
                'message': "Failed to establish a new connection: %s" % e
            })
        except exceptions.RequestException:
            result.update({
                'message': "Connection to %s timed out.",
            })
        return result

    def get_wp_coverages(self, params=None):
        result = set_result()
        headers = {'Authorization': self.apiToken, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        try:
            url = self.url + 'coverages'
            req = PreparedRequest()
            req.prepare_url(url, params)
            data_received = rq('GET', req.url, headers=headers, data=payload)
            result = self.handle_response(result, data_received)
        except exceptions.HTTPError as e:
            result.update({
                'message': "Failed to establish a new connection: %s" % e
            })
        except exceptions.RequestException:
            result.update({
                'message': "Connection to %s timed out.",
            })
        return result

    def get_wp_employee(self, params=None):
        result = set_result()
        headers = {'Authorization': self.apiToken, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        try:
            url = self.url + 'employees'
            req = PreparedRequest()
            req.prepare_url(url, params)
            data_received = requests.request(method='GET', url=req.url, headers=headers, data=payload)
            result = self.handle_response(result, data_received)
        except exceptions.HTTPError as e:
            result.update({
                'message': "Failed to establish a new connection: %s" % e
            })
        except exceptions.RequestException:
            result.update({
                'message': "Connection to %s timed out.",
            })
        return result

    def get_wp_categories(self, params=None):
        result = set_result()
        headers = {'Authorization': self.apiToken, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        try:
            url = self.url + '/help_desk/categories'
            req = PreparedRequest()
            req.prepare_url(url, params)
            data_received = requests.request(method='GET', url=req.url, headers=headers, data=payload)
            result = self.handle_response(result, data_received)
        except exceptions.HTTPError as e:
            result.update({
                'message': "Failed to establish a new connection: %s" % e
            })
        except exceptions.RequestException:
            result.update({
                'message': "Connection to %s timed out.",
            })
        return result
