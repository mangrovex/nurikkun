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
    _name = 'smartolt.connector'
    _description = 'Interfaz con SmartOLT'

    name = fields.Char()
    active = fields.Boolean(
        string='Estado')
    url = fields.Char()
    api_key = fields.Char()
    description = fields.Text()

    @api.model
    def handle_response(self, result, response):
        if response.status_code == 200:
            try:
                json_data = json.loads(response.content.decode('utf-8'))
                if json_data['status'] == 200:
                    result.update({
                        'status': json_data['status'],
                        'meta': json_data['text']
                    })
            except ValueError as e:
                result.update({
                    'message': "Error:  %s" % e
                })
        return result

    def get_olts(self, params=None):
        result = set_result()
        headers = {
            'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        try:
            url = self.url + '/api/system/get_olts'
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

    def get_olts_uptime(self):
        result = set_result()
        headers = {
            'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        try:
            url = self.url + '/api/olt/get_olts_uptime_and_env_temperature'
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

    def get_olt_cards(self, olt_id):
        result = set_result()
        headers = {
            'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({payload_in})
        try:
            url = self.url + f'/api/system/get_olt_cards_details/{olt_id}'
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

    def get_olt_pon_port(self, olt_id):
        result = set_result()
        headers = {
            'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({payload_in})
        try:
            url = self.url + f'/api/system/get_olt_pon_ports_details/{olt_id}'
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

    def get_outage_pons(self, olt_id):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        try:
            url = self.url + f'/api/system/get_outage_pons/{olt_id}'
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

    def get_olt_uplink(self, olt_id):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        try:
            url = self.url + f'/api/system/get_olt_uplink_ports_details/{olt_id}'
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

    def get_onu_types(self, client_in=None):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        try:
            if client_in:
                url = self.url + '/api/system/get_onu_types'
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

    def get_onu_types_by_pon_type(self, pon_type):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        try:
            url = self.url + f'/api/system/get_onu_types_by_pon_type/{pon_type}'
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

    def get_oun_type_image(self, onu_type_unique_id):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        try:
            url = self.url + f'/api/system/get_onu_type_image/{onu_type_unique_id}'
            # req = PreparedRequest()
            # req.prepare_url(url, params)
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

    def add_oun_type(self, name, pon_type, ports, wifi, voip, catv, profile, capability):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'name': name,
            'pon_type': pon_type,
            'ethernet_ports_nr': ports,
            'wifi_ssids_nr': wifi,
            'voip_ports_nr': voip,
            'catv': catv,
            'allow_custom_profiles': profile,
            'capability': capability
        })
        files = []
        try:
            url = self.url + '/api/system/add_onu_type'
            data_received = rq('POST', url=url, headers=headers, data=payload, files=files)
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

    def get_zone_list(self):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        try:
            url = self.url + '/api/system/get_zones'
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

    def add_zone(self, zone):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({'zone': zone})
        files = []
        try:
            url = self.url + '/api/system/add_zone'
            data_received = rq('POST', url, headers=headers, data=payload, files=files)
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

    def get_odbs(self, zone_id):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        try:
            url = self.url + f'/api/system/get_odbs/{zone_id}'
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

    def add_odb(self, zone, name, ports, latitude=None, longitude=None):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps(
            {'zone': zone,
             'name': name,
             'nr_of_ports': ports,
             'latitude': latitude,
             'longitude': longitude
             })
        files = []
        try:
            url = self.url + '/api/system/add_odb'
            data_received = rq('POST', url, headers=headers, data=payload, files=files)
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

    def get_speed_profiles(self):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        try:
            url = self.url + '/api/system/get_speed_profiles'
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

    def get_vlans(self, olt_id):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        try:
            url = self.url + f'/api/olt/get_vlans/{olt_id}'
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

    def add_vlan(self, vlan, description, iptv, voip, dhcp, to_lan):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'vlan': vlan,
            'description': description,
            'for_iptv': iptv,
            'for_mgnt_voip': voip,
            'dhcp_snooping': dhcp,
            'lan_to_lan': to_lan
        })
        files = []
        try:
            url = self.url + '/api/olt/add_vlan/{olt_id}'
            data_received = rq('GET', url, headers=headers, data=payload, files=files)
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

    def get_billing_details(self):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        try:
            url = self.url + '/api/system/get_billing_details'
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

    def unconfigured_onus(self, params=None):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        try:
            url = self.url + '/api/onu/unconfigured_onus'
            req = PreparedRequest()
            req.prepare_url(url, params)
            data_received = rq('GET', re.url, headers=headers, data=payload)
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

    def unconfigured_onus_for_olt(self, olt_id, params=None):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps(data)
        try:
            url = self.url + f'/api/onu/unconfigured_onus_for_olt/{olt_id}'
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

    def get_onus_statuses(self, params=None):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({data})
        # url = "https://{{subdomain}}.smartolt.com/api/onu/get_onus_statuses?olt_id=1&board=2&port=3&zone=City Centre"
        try:
            url = self.url + '/api/onu/get_onus_statuses'
            req = PreparedRequest()
            req.prepare_url(url, params)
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

    def order_assing(self, params=None):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({data})
        # url = "https://{{subdomain}}.smartolt.com/api/onu/get_onus_administrative_statuses?olt_id=1&board=2&port=3&zone=City Centre"
        try:
            url = self.url + '/api/onu/get_onus_administrative_statuses'
            req = PreparedRequest()
            req.prepare_url(url, params)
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

    def get_onus_catv_statuses(self, params=None):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        # url = "https://{{subdomain}}.smartolt.com/api/onu/get_onus_catv_statuses?olt_id=1&board=2&port=3&zone=City Centre"
        try:
            url = self.url + '/api/onu/get_onus_catv_statuses'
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

    def get_onus_signals(self, params=None):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        # url = "https://{{subdomain}}.smartolt.com/api/onu/get_onus_signals?olt_id=1&board=2&port=3&zone=City Centre"
        try:
            url = self.url + '/api/onu/get_onus_signals'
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

    def get_all_onus_details(self, params):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        # url = "https://{{subdomain}}.smartolt.com/api/onu/get_all_onus_details?olt_id=1&board=2&port=3&zone=City Centre"
        try:
            url = self.url + '/api/onu/get_all_onus_details'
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

    def get_all_onus_gps_coordinates(self):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        # url = "https://{{subdomain}}.smartolt.com/api/onu/get_all_onus_gps_coordinates"
        try:
            url = self.url + '/api/onu/get_all_onus_gps_coordinates'
            data_received = rq('GET', url=url, headers=headers, data=payload)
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

    def get_onu_status(self, onu_external_id):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        # url = "https://{{subdomain}}.smartolt.com/api/onu/get_onu_status/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/get_onu_status/{onu_external_id}'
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

    def get_onu_administrative_status(self, onu_external_id):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        # url = "https://{{subdomain}}.smartolt.com/api/onu/get_onu_administrative_status/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/get_onu_administrative_status/{onu_external_id}'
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

    def get_onu_catv_status(self, onu_external_id):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        # url = "https://{{subdomain}}.smartolt.com/api/onu/get_onu_catv_status/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/get_onu_catv_status/{onu_external_id}'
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

    def get_onu_signal(self, onu_external_id):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        # url = "https://{{subdomain}}.smartolt.com/api/onu/get_onu_signal/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/get_onu_signal/{onu_external_id}'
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

    def get_onu_details(self, onu_external_id):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        # url = "https://{{subdomain}}.smartolt.com/api/onu/get_onu_details/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/get_onu_details/{onu_external_id}'
            data_received = requests.request(method='GET', url=url, headers=headers, data=payload)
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

    def get_onus_details_by_sn(self, onu_sn):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        # url = "https://{{subdomain}}.smartolt.com/api/onu/get_onus_details_by_sn/ZTEGC1D48C98"
        try:
            url = self.url + f'/api/onu/get_onus_details_by_sn/{onu_sn}'
            data_received = requests.request(method='GET', url=url, headers=headers, data=payload)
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

    def get_onu_full_status_info(self, onu_external_id):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        # url = "https://{{subdomain}}.smartolt.com/api/onu/get_onu_full_status_info/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/get_onu_full_status_info/{onu_external_id}'
            data_received = requests.request(method='GET', url=url, headers=headers, data=payload)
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

    def get_running_config(self, onu_external_id):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        # url = "https://{{subdomain}}.smartolt.com/api/onu/get_running_config/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/get_running_config/{onu_external_id}'
            data_received = requests.request(method='GET', url=url, headers=headers, data=payload)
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

    def get_onu_signal_graph(self, onu_external_id, graph_type):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        # url = "https://{{subdomain}}.smartolt.com/api/onu/get_onu_signal_graph/{{onu_external_id}}/{{graph_type}}"
        try:
            url = self.url + f'/api/onu/get_onu_signal_graph/{onu_external_id}/{graph_type}'
            data_received = requests.request(method='GET', url=url, headers=headers, data=payload)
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

    def get_onu_traffic_graph(self, onu_external_id, graph_type):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        # url = "https://{{subdomain}}.smartolt.com/api/onu/get_onu_traffic_graph/{{onu_external_id}}/{{graph_type}}"
        try:
            url = self.url + f'/api/onu/get_onu_traffic_graph/{onu_external_id}/{graph_type}'
            data_received = requests.request(method='GET', url=url, headers=headers, data=payload)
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

    def get_onu_speed_profiles(self, onu_external_id):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        # url = "https://{{subdomain}}.smartolt.com/api/onu/get_onu_speed_profiles/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/get_onu_speed_profiles/{onu_external_id}'
            data_received = requests.request(method='GET', url=url, headers=headers, data=payload)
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

    def save_config(self):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        # url = "https://{{subdomain}}.smartolt.com/api/system/save_config"
        try:
            url = self.url + f'/api/system/save_config'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload)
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

    def authorize_onu(self, olt_id, pon_type, board, port, sn, onu_type, onu_mode, vlan, zone, odb, name,
                      address_or_comment, onu_external_id, cvlan=None, svlan=None, custom_profile=None,
                      tag_transform_mode=None, use_other_all_tls_vlan=None, upload_speed_profile_name=None,
                      download_speed_profile_name=None):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'olt_id': olt_id,
            'pon_type': pon_type,
            'board': board,
            'port': port,
            'sn': sn,
            'vlan': vlan,
            'onu_type': onu_type,
            'zone': zone,
            'odb': odb,
            'name': name,
            'address_or_comment': address_or_comment,
            'onu_mode': onu_mode,
            'onu_external_id': onu_external_id,
            'cvlan': cvlan,
            'svlan': svlan,
            'custom_profile': custom_profile,
            'tag_transform_mode': tag_transform_mode,
            'use_other_all_tls_vlan': use_other_all_tls_vlan,
            'upload_speed_profile_name': upload_speed_profile_name,
            'download_speed_profile_name': download_speed_profile_name
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/authorize_onu"
        try:
            url = self.url + f'/api/onu/authorize_onu'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def move_onu(self, onu_external_id, olt_id, board, port):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'olt_id': olt_id,
            'board': board,
            'port': port
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/move/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/move/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def update_sn(self, onu_external_id, new_sn):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'new_sn': new_sn
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/update_sn/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/update_sn/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def change_onu_type(self, onu_external_id, onu_type):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'onu_type': onu_type
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/change_onu_type/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/change_onu_type/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def change_custom_profile(self, onu_external_id, custom_profile):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'custom_profile': custom_profile
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/change_custom_profile/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/change_custom_profile/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def update_location_details(self, onu_external_id, zone, odb, name, address_or_comment, contact, latitude,
                                longitude):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'zone': zone,
            'odb': odb,
            'name': name,
            'address_or_comment': address_or_comment,
            'contact': contact,
            'latitude': latitude,
            'longitude': longitude,
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/update_location_details/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/update_location_details/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def update_unique_external_id(self, onu_external_id):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'onu_external_id': onu_external_id,
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/update_unique_external_id/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/update_unique_external_id/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def update_unique_external_id_by_board_port_onu(self, olt_id, board, port, onu_number, onu_external_id):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'olt_id': olt_id,
            'board': board,
            'port': port,
            'onu_number': onu_number,
            'onu_external_id': onu_external_id,
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/update_unique_external_id_by_board_port_onu"
        try:
            url = self.url + f'/api/onu/update_unique_external_id_by_board_port_onu'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def update_unique_external_id_by_sn(self, olt_id, sn, onu_external_id):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'olt_id': olt_id,
            'sn': sn,
            'onu_external_id': onu_external_id,
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/update_unique_external_id_by_sn"
        try:
            url = self.url + f'/api/onu/update_unique_external_id_by_sn'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def update_attached_vlans(self, add_vlans, remove_vlans, onu_external_id):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'add_vlans': add_vlans,
            'remove_vlans': remove_vlans
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/update_attached_vlans/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/update_attached_vlans/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def update_main_vlan(self, vlan, onu_external_id):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'vlan': vlan
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/update_main_vlan/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/update_main_vlan/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def update_onu_mode(self, onu_mode, onu_external_id):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'onu_mode': onu_mode
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/update_onu_mode/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/update_onu_mode/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def set_onu_mgmt_ip_inactive(self, onu_external_id):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/set_onu_mgmt_ip_inactive/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/set_onu_mgmt_ip_inactive/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def set_onu_mgmt_ip_static_ip(self, onu_external_id, vlan, ipv4_address, subnet_mask, gateway, dns1, dns2,
                                  cvlan=None, svlan=None, tag_transform_mode=None):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'vlan': vlan,
            'cvlan': cvlan,
            'svlan': svlan,
            'tag_transform_mode': tag_transform_mode,
            'ipv4_address': ipv4_address,
            'subnet_mask': subnet_mask,
            'gateway': gateway,
            'dns1': dns1,
            'dns2': dns2
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/set_onu_mgmt_ip_static_ip/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/set_onu_mgmt_ip_static_ip/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def set_onu_mgmt_ip_dhcp(self, onu_external_id, vlan, cvlan=None, svlan=None, tag_transform_mode=None):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'vlan': vlan,
            'cvlan': cvlan,
            'svlan': svlan,
            'tag_transform_mode': tag_transform_mode
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/set_onu_mgmt_ip_dhcp/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/set_onu_mgmt_ip_dhcp/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def enable_tr069(self, onu_external_id, tr069_profile):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'tr069_profile': tr069_profile
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/enable_tr069/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/enable_tr069/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def disable_tr069(self, onu_external_id):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/disable_tr069/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/disable_tr069/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def set_onu_voip_disabled(self, onu_external_id):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/set_onu_voip_disabled/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/set_onu_voip_disabled/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def set_onu_voip_enabled(self, onu_external_id, voip_attach_to):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'voip_attach_to': voip_attach_to
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/set_onu_voip_enabled/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/set_onu_voip_enabled/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def enable_onu_voip_port(self, onu_external_id, voip_port, phone_number, password, voip_profile_name=None,
                             sip_userid=None):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'voip_port': voip_port,
            'voip_profile_name': voip_profile_name,
            'sip_userid': sip_userid,
            'phone_number': phone_number,
            'password': password
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/enable_onu_voip_port/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/enable_onu_voip_port/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def disable_onu_voip_port(self, onu_external_id, voip_port):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'voip_port': voip_port
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/disable_onu_voip_port/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/disable_onu_voip_port/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def set_onu_wan_mode_setup_via_onu_webpage(self, onu_external_id):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/set_onu_wan_mode_setup_via_onu_webpage/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/set_onu_wan_mode_setup_via_onu_webpage/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def set_onu_wan_mode_dhcp(self, onu_external_id, configuration_method, ip_protocol, ipv6_address_mode, ipv6_address,
                              ipv6_gateway, ipv6_prefix_delegation_mode, ipv6_prefix_address):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'configuration_method': configuration_method,
            'ip_protocol': ip_protocol,
            'ipv6_address_mode': ipv6_address_mode,
            'ipv6_address': ipv6_address,
            'ipv6_gateway': ipv6_gateway,
            'ipv6_prefix_delegation_mode': ipv6_prefix_delegation_mode,
            'ipv6_prefix_address': ipv6_prefix_address
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/set_onu_wan_mode_dhcp/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/set_onu_wan_mode_dhcp/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def set_onu_wan_mode_static_ip(self, onu_external_id, ipv4_address, subnet_mask, gateway, dns1, dns2,
                                   configuration_method=None, ip_protocol=None, ipv6_address_mode=None,
                                   ipv6_address=None, ipv6_gateway=None, ipv6_prefix_delegation_mode=None,
                                   ipv6_prefix_address=None):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'ipv4_address': ipv4_address,
            'subnet_mask': subnet_mask,
            'gateway': gateway,
            'configuration_method': configuration_method,
            'ip_protocol': ip_protocol,
            'ipv6_address_mode': ipv6_address_mode,
            'ipv6_address': ipv6_address,
            'ipv6_gateway': ipv6_gateway,
            'ipv6_prefix_delegation_mode': ipv6_prefix_delegation_mode,
            'ipv6_prefix_address': ipv6_prefix_address,
            'dns1': dns1,
            'dns2': dns2})
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/set_onu_wan_mode_static_ip/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/set_onu_wan_mode_static_ip/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def set_onu_wan_mode_pppoe(self, onu_external_id, username, password,
                               configuration_method=None, ip_protocol=None, ipv6_address_mode=None,
                               ipv6_address=None, ipv6_gateway=None, ipv6_prefix_delegation_mode=None,
                               ipv6_prefix_address=None):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'username': username,
            'password': password,
            'configuration_method': configuration_method,
            'ip_protocol': ip_protocol,
            'ipv6_address_mode': ipv6_address_mode,
            'ipv6_address': ipv6_address,
            'ipv6_gateway': ipv6_gateway,
            'ipv6_prefix_delegation_mode': ipv6_prefix_delegation_mode,
            'ipv6_prefix_address': ipv6_prefix_address
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/set_onu_wan_mode_pppoe/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/set_onu_wan_mode_pppoe/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def set_onu_wan_configuration_method(self, onu_external_id, configuration_method):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'configuration_method': configuration_method
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/set_onu_wan_configuration_method/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/set_onu_wan_configuration_method/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def set_onu_wan_ip_version(self, onu_external_id, configuration_method, ip_protocol, ipv6_address_mode,
                               ipv6_address, ipv6_gateway, ipv6_prefix_delegation_mode, ipv6_prefix_address):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'configuration_method': configuration_method,
            'ip_protocol': ip_protocol,
            'ipv6_address_mode': ipv6_address_mode,
            'ipv6_address': ipv6_address,
            'ipv6_gateway': ipv6_gateway,
            'ipv6_prefix_delegation_mode': ipv6_prefix_delegation_mode,
            'ipv6_prefix_address': ipv6_prefix_address
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/set_onu_wan_ip_version/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/set_onu_wan_ip_version/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def update_max_mac_learn(self, onu_external_id, enable_max_mac_learn, max_mac_learn):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'enable_max_mac_learn': enable_max_mac_learn,
            'max_mac_learn': max_mac_learn
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/update_max_mac_learn/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/update_max_mac_learn/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def enable_ip_dhcp_snooping(self, onu_external_id):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/enable_ip_dhcp_snooping/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/enable_ip_dhcp_snooping/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def disable_ip_dhcp_snooping(self, onu_external_id):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/disable_ip_dhcp_snooping/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/disable_ip_dhcp_snooping/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def enable_dhcp_option82(self, onu_external_id):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/enable_dhcp_option82/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/enable_dhcp_option82/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def disable_dhcp_option82(self, onu_external_id):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/disable_dhcp_option82/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/disable_dhcp_option82/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def enable_ip_source_guard(self, onu_external_id):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/enable_ip_source_guard/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/enable_ip_source_guard/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def disable_ip_source_guard(self, onu_external_id):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/disable_ip_source_guard/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/disable_ip_source_guard/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def enable_allow_remote_access_to_wan_ip(self, onu_external_id, allow_access_from):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'allow_access_from': allow_access_from
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/enable_allow_remote_access_to_wan_ip/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/enable_allow_remote_access_to_wan_ip/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def disable_allow_remote_access_to_wan_ip(self, onu_external_id):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/disable_allow_remote_access_to_wan_ip/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/disable_allow_remote_access_to_wan_ip/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def update_onu_speed_profiles(self, onu_external_id, upload_speed_profile_name, download_speed_profile_name):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'upload_speed_profile_name': upload_speed_profile_name,
            'download_speed_profile_name': download_speed_profile_name
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/update_onu_speed_profiles/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/update_onu_speed_profiles/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def bulk_update_speed_profiles(self, onus_external_ids, upload_speed_profile_name, download_speed_profile_name):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'onus_external_ids': onus_external_ids,
            'upload_speed_profile_name': upload_speed_profile_name,
            'download_speed_profile_name': download_speed_profile_name
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/bulk_update_speed_profiles"
        try:
            url = self.url + f'/api/onu/bulk_update_speed_profiles'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def update_service_port(self, onu_external_id, service_port, cvlan=None, tag_transform_mode=None,
                            use_other_all_tls_vlan=None,
                            vlan=None, upload_speed_profile_name=None, download_speed_profile_name=None):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'service_port': service_port,
            'cvlan': cvlan,
            'tag_transform_mode': tag_transform_mode,
            'use_other_all_tls_vlan': use_other_all_tls_vlan,
            'vlan': vlan,
            'upload_speed_profile_name': upload_speed_profile_name,
            'download_speed_profile_name': download_speed_profile_name
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/update_service_port/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/update_service_port/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def set_ethernet_port_lan(self, onu_external_id, ethernet_port, dhcp):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'ethernet_port': ethernet_port,
            'dhcp': dhcp
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/set_ethernet_port_lan/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/update_service_port/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def set_ethernet_port_iptv(self, onu_external_id, ethernet_port, dhcp):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'ethernet_port': ethernet_port,
            'dhcp': dhcp
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/set_ethernet_port_iptv/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/set_ethernet_port_iptv/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def set_ethernet_port_access(self, onu_external_id, ethernet_port, vlan, dhcp):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'ethernet_port': ethernet_port,
            'vlan': vlan,
            'dhcp': dhcp
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/set_ethernet_port_access/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/set_ethernet_port_access/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def set_ethernet_port_hybrid(self, onu_external_id, ethernet_port, vlan, allowed_vlans, dhcp):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'ethernet_port': ethernet_port,
            'vlan': vlan,
            'allowed_vlans': allowed_vlans,
            'dhcp': dhcp
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/set_ethernet_port_hybrid/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/set_ethernet_port_hybrid/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def set_ethernet_port_trunk(self, onu_external_id, ethernet_port, allowed_vlans, dhcp):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'ethernet_port': ethernet_port,
            'allowed_vlans': allowed_vlans,
            'dhcp': dhcp
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/set_ethernet_port_trunk/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/set_ethernet_port_trunk/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def set_ethernet_port_transparent(self, onu_external_id, ethernet_port, dhcp):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'ethernet_port': ethernet_port,
            'dhcp': dhcp
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/set_ethernet_port_transparent/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/set_ethernet_port_transparent/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def shutdown_ethernet_port(self, onu_external_id, ethernet_port):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'ethernet_port': ethernet_port
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/shutdown_ethernet_port/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/shutdown_ethernet_port/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def set_wifi_port_lan(self, onu_external_id, wifi_port, dhcp, ssid, password, authentication_mode):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'wifi_port': wifi_port,
            'dhcp': dhcp,
            'ssid': ssid,
            'password': password,
            'authentication_mode': authentication_mode
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/set_wifi_port_lan/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/set_wifi_port_lan/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def set_wifi_port_iptv(self, onu_external_id, wifi_port, dhcp, ssid, password, authentication_mode):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'wifi_port': wifi_port,
            'dhcp': dhcp,
            'ssid': ssid,
            'password': password,
            'authentication_mode': authentication_mode
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/set_wifi_port_iptv/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/set_wifi_port_iptv/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def set_wifi_port_access(self, onu_external_id, wifi_port, vlan, dhcp, ssid, password, authentication_mode):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'wifi_port': wifi_port,
            'vlan': vlan,
            'dhcp': dhcp,
            'ssid': ssid,
            'password': password,
            'authentication_mode': authentication_mode
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/set_wifi_port_access/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/set_wifi_port_access/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def set_wifi_port_hybrid(self, onu_external_id, wifi_port, vlan, allowed_vlans, dhcp, ssid, password,
                             authentication_mode):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'wifi_port': wifi_port,
            'vlan': vlan,
            'allowed_vlans': allowed_vlans,
            'dhcp': dhcp,
            'ssid': ssid,
            'password': password,
            'authentication_mode': authentication_mode
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/set_wifi_port_hybrid/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/set_wifi_port_hybrid/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def set_wifi_port_trunk(self, onu_external_id, wifi_port, allowed_vlans, dhcp, ssid, password, authentication_mode):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'wifi_port': wifi_port,
            'allowed_vlans': allowed_vlans,
            'dhcp': dhcp,
            'ssid': ssid,
            'password': password,
            'authentication_mode': authentication_mode
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/set_wifi_port_trunk/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/set_wifi_port_trunk/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def set_wifi_port_transparent(self, onu_external_id, wifi_port, dhcp, ssid, password, authentication_mode):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'wifi_port': wifi_port,
            'dhcp': dhcp,
            'ssid': ssid,
            'password': password,
            'authentication_mode': authentication_mode
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/set_wifi_port_transparent/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/set_wifi_port_transparent/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def shutdown_wifi_port(self, onu_external_id, wifi_port):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'wifi_port': wifi_port
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/shutdown_wifi_port/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/shutdown_wifi_port/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def enable_iptv(self, onu_external_id, vlan, cvlan, svlan, tag_transform_mode, upload_speed_profile_name,
                    download_speed_profile_name, allowed_macs, filtered_macs):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'vlan': vlan,
            'cvlan': cvlan,
            'svlan': svlan,
            'tag_transform_mode': tag_transform_mode,
            'upload_speed_profile_name': upload_speed_profile_name,
            'download_speed_profile_name': download_speed_profile_name,
            'allowed_macs': allowed_macs,
            'filtered_macs': filtered_macs
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/enable_iptv/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/enable_iptv/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def disable_iptv(self, onu_external_id):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/disable_iptv/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/disable_iptv/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def enable_catv(self, onu_external_id):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/enable_catv/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/enable_catv/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def bulk_enable_catv(self, onu_external_ids):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'onu_external_ids': onu_external_ids
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/bulk_enable_catv"
        try:
            url = self.url + f'/api/onu/bulk_enable_catv'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def disable_catv(self, onu_external_id):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/disable_catv/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/disable_catv/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def bulk_disable_catv(self, onu_external_ids):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'onu_external_ids': onu_external_ids
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/bulk_disable_catv"
        try:
            url = self.url + f'/api/onu/bulk_disable_catv'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def reboot(self, onu_external_id):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/reboot/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/reboot/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def resync_config(self, onu_external_id):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/resync_config/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/resync_config/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def restore_factory_defaults(self, onu_external_id):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/restore_factory_defaults/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/restore_factory_defaults/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def disable(self, onu_external_id):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/disable/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/disable/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def bulk_disable(self, onu_external_ids):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'onu_external_ids': onu_external_ids
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/bulk_disable"
        try:
            url = self.url + f'/api/onu/bulk_disable'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def enable(self, onu_external_id):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/enable/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/enable/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def bulk_enable(self, onu_external_ids):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({
            'onu_external_ids': onu_external_ids
        })
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/bulk_enable"
        try:
            url = self.url + f'/api/onu/bulk_enable'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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

    def delete(self, onu_external_id):
        result = set_result()
        headers = {'X-Token': self.api_key, 'Content-Type': 'application/json'}
        payload = json.dumps({})
        files = []
        # url = "https://{{subdomain}}.smartolt.com/api/onu/delete/{{onu_external_id}}"
        try:
            url = self.url + f'/api/onu/delete/{onu_external_id}'
            data_received = requests.request(method='POST', url=url, headers=headers, data=payload, files=files)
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
