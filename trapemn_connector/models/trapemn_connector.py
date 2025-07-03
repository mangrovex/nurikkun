import json
import logging
import urllib3
import requests

from odoo import models, fields, api

_logger = logging.getLogger(__name__)


def set_result():
    return {
        'status': 999,
        'error': '',
        'message': '',
        'code': 999,
        'messages': '',
        'enabled': '',
        'macs': '',
        'credenciales': ''
    }


class TrapemnConnector(models.Model):
    _name = 'trapemn.connector'
    _description = 'Trapemn Connector'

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
                if json_data.get('error') is not None:
                    result.update({
                        'status': response.status_code,
                        'error': json_data['error']
                    })
                if json_data.get('message') is not None:
                    result.update({
                        'message': json_data['message']
                    })
                if json_data.get('code') is not None:
                    result.update({
                        'code': json_data['code']
                    })

                if json_data.get('messages') is not None:
                    result.update({
                        'messages': json_data['messages'],
                    })
                if json_data.get('clients') is not None:
                    result.update({
                        'clients': json_data['clients'],
                    })
                if json_data.get('enabled') is not None:
                    result.update({
                        'enabled': json_data['enabled'],
                    })
                if json_data.get('macs') is not None:
                    result.update({
                        'macs': json_data['macs']
                    })
                if json_data.get('credenciales') is not None:
                    result.update({
                        'credenciales': json_data['credenciales']
                    })
            except ValueError as e:
                result.update({
                    'message': "Error: %s" % e
                })
        else:
            content = response.content
            result.update({
                'status': response.status_code,
                'message': content
            })
        return result

    def post_register_client(self, payload):
        result = set_result()
        headers = {
            'Content-Type': 'application/json'
        }
        try:
            url = self.url + '/register-client'
            data_received = requests.post(url, params={'token': self.apiToken}, headers=headers,
                                          data=json.dumps(payload), verify='')
            result = self.handle_response(result, data_received)
        except requests.exceptions.Timeout:
            result.update({
                'message': "Connection timed out.",
            })
        except requests.exceptions.TooManyRedirects:
            result.update({
                'message': "Too many redirects.",
            })
        except requests.exceptions.RequestException as e:
            result.update({
                'message': "Failed to establish a new connection: %s" % e
            })
        return result

    def post_disable_client(self, payload):
        result = set_result()
        headers = {'Content-Type': 'application/json'}
        data = json.dumps(payload)
        try:
            url = self.url + '/disable-client?token=%s' % self.apiToken
            data_received = requests.request('POST', url, headers=headers, data=data )
            result = self.handle_response(result, data_received)
        except requests.exceptions.Timeout:
            result.update({
                'message': "Connection timed out.",
            })
        except requests.exceptions.TooManyRedirects:
            result.update({
                'message': "Too many redirects.",
            })
        except requests.exceptions.RequestException as e:
            result.update({
                'message': "Failed to establish a new connection: %s" % e.strerror
            })
        return result

    def post_enable_client(self, payload):
        result = set_result()
        headers = {'Content-Type': 'application/json'}
        try:
            url = self.url + '/enable-client?token=%s' % self.apiToken
            data_received = requests.request('POST', url, headers=headers, data=json.dumps(payload), verify='')
            result = self.handle_response(result, data_received)
        except requests.exceptions.Timeout:
            result.update({
                'message': "Connection timed out.",
            })
        except requests.exceptions.TooManyRedirects:
            result.update({
                'message': "Too many redirects.",
            })
        except requests.exceptions.RequestException as e:
            result.update({
                'message': "Failed to establish a new connection: %s" % e.strerror
            })
        return result

    def post_modify_client(self, payload):
        result = set_result()
        headers = {'Content-Type': 'application/json'}
        try:
            url = self.url + '/modify-client?token=%s' % self.apiToken
            data_received = requests.request('POST', url, headers=headers, data=json.dumps(payload), verify='')
            result = self.handle_response(result, data_received)
        except requests.exceptions.Timeout:
            result.update({
                'message': "Connection timed out.",
            })
        except requests.exceptions.TooManyRedirects:
            result.update({
                'message': "Too many redirects.",
            })
        except requests.exceptions.RequestException as e:
            result.update({
                'message': "Failed to establish a new connection: %s" % e.strerror
            })
        return result

    def post_delete_client(self, payload):
        result = set_result()
        headers = {'Content-Type': 'application/json'}
        try:
            url = self.url + '/delete-client?token=%s' % self.apiToken
            data_received = requests.request('POST', url, headers=headers, data=json.dumps(payload), verify='')
            result = self.handle_response(result, data_received)
        except requests.exceptions.Timeout:
            result.update({
                'message': "Connection timed out.",
            })
        except requests.exceptions.TooManyRedirects:
            result.update({
                'message': "Too many redirects.",
            })
        except requests.exceptions.RequestException as e:
            result.update({
                'message': "Failed to establish a new connection: %s" % e.strerror
            })
        return result

    # def post_desvincular_dispositivo(self, payload):
    #     result = set_result()
    #     headers = {'Content-Type': 'application/json'}
    #     try:
    #         url = self.url + '/desvincular-dispositivo?token=%s' % self.apiToken
    #         data_received = requests.request('POST', url, headers=headers, data=json.dumps(payload), verify='')
    #         result = self.handle_response(result, data_received)
    #     except requests.exceptions.Timeout:
    #         result.update({
    #             'message': "Connection timed out.",
    #         })
    #     except requests.exceptions.TooManyRedirects:
    #         result.update({
    #             'message': "Too many redirects.",
    #         })
    #     except requests.exceptions.RequestException as e:
    #         result.update({
    #             'message': "Failed to establish a new connection: %s" % e.strerror
    #         })
    #     return result

    def post_desvincular_dispositivo(self, payload):
        result = set_result()
        headers = {'Content-Type': 'application/json'}
        try:
            url = self.url + '/vincular-desvincular?token=%s' % self.apiToken
            data_received = requests.request('POST', url, headers=headers, data=json.dumps(payload))
            result = self.handle_response(result, data_received)
        except requests.exceptions.Timeout:
            result.update({
                'message': "Connection timed out.",
            })
        except requests.exceptions.TooManyRedirects:
            result.update({
                'message': "Too many redirects.",
            })
        except requests.exceptions.RequestException as e:
            result.update({
                'message': "Failed to establish a new connection: %s" % e.strerror
            })
        return result

    def post_crear_mac(self, payload):
        result = set_result()
        headers = {'Content-Type': 'application/json'}
        try:
            url = self.url + '/crear-mac' % self.apiToken
            data_received = requests.request('POST', url, headers=headers, data=json.dumps(payload), verify='')
            result = self.handle_response(result, data_received)
        except requests.exceptions.Timeout:
            result.update({
                'message': "Connection timed out.",
            })
        except requests.exceptions.TooManyRedirects:
            result.update({
                'message': "Too many redirects.",
            })
        except requests.exceptions.RequestException as e:
            result.update({
                'message': "Failed to establish a new connection: %s" % e.strerror
            })
        return result

    def post_delete_mac(self, payload):
        result = set_result()
        headers = {'Content-Type': 'application/json'}
        try:
            url = self.url + '/eliminar-mac?token=%s' % self.apiToken
            data_received = requests.request('POST', url, headers=headers, data=json.dumps(payload), verify='')
            result = self.handle_response(result, data_received)
        except requests.exceptions.Timeout:
            result.update({
                'message': "Connection timed out.",
            })
        except requests.exceptions.TooManyRedirects:
            result.update({
                'message': "Too many redirects.",
            })
        except requests.exceptions.RequestException as e:
            result.update({
                'message': "Failed to establish a new connection: %s" % e.strerror
            })
        return result

    def post_get_clients(self, payload):
        result = set_result()
        headers = {
            'Content-Type': 'application/json'
        }
        try:
            urllib3.disable_warnings()
            url = self.url + '/get-clients?token=%s' % self.apiToken
            data_received = requests.post(url, headers=headers, data=payload, verify='')
            result = self.handle_response(result, data_received)
        except requests.exceptions.Timeout:
            result.update({
                'message': "Connection timed out.",
            })
        except requests.exceptions.TooManyRedirects:
            result.update({
                'message': "Too many redirects.",
            })
        except requests.exceptions.RequestException as e:
            result.update({
                'message': "Failed to establish a new connection: %s" % e
            })
        return result
