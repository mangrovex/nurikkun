import logging

import odoo
from odoo import http, _
from odoo.http import request
from .controller_base import mw_api_wrapper, MwApiError, mw_api_route

_logger = logging.getLogger(__name__)


class AuthController(http.Controller):

    @mw_api_route(
        route=['/mw_api/auth/token'], methods=['POST'], )
    @mw_api_wrapper(token=False, paginate=False, get_json=True, )
    def mw_api_auth_token_post(self, mw_api, **kw):
        login = mw_api.get_data_param_by_name('login', str)
        user = request.env['res.users'].sudo().search([
            ('login', '=', login)], limit=1)
        if not user:
            raise MwApiError('auth_error', 'Wrong login / password',
                             'wrong login {}'.format(login))
        password = mw_api.get_data_param_by_name('password', str)
        db = request.env.cr.dbname
        try:
            request.env['res.users'].sudo().check(db, user.id, password)
        except Exception as e:
            raise MwApiError('auth_error', 'Wrong phone / password', e)
        env = odoo.api.Environment(
            request.env.cr, user.id, request.env.context)
        env['res.users.log'].create({})
        token = request.env['mw.api.token'].sudo().search([('user_id', '=', user.id)], limit=1)
        if not token:
            token = request.env['mw.api.token'].sudo().create({'user_id': user.id})
        else:
            if token.is_expired:
                raise MwApiError(
                    'auth_error', _('No token were given or given wrong one'),
                    'token_expired')
        data_response = token.mw_api_get_record_value()
        return mw_api.data_response(data_response)

    @mw_api_route(route='/mw_api/auth/token/refresh', methods=['POST'], )
    @mw_api_wrapper(token=False, paginate=False, get_json=True, )
    def mw_api_auth_token_refresh_post(self, mw_api, **kw):
        token = mw_api.get_data_param_by_name('refreshToken', str)
        token = request.env['mw.api.token'].refresh_token_by_refresh_token(
            token)
        if token.is_refresh_token_expired:
            raise MwApiError(
                'auth_error', _('No token were given or given wrong one'),
                'refresh_token_expired')
        return mw_api.data_response(token.mw_api_get_record_value())

    @mw_api_route(route='/mw_api/auth/token', methods=['DELETE'], )
    @mw_api_wrapper(token=False, paginate=False, get_json=True, )
    def mw_api_auth_token_delete(self, mw_api, **kw):
        # mw_api.token.unlink()
        login = mw_api.get_data_param_by_name('login', str)
        user = request.env['res.users'].sudo().search([
            ('login', '=', login)], limit=1)
        if not user:
            raise MwApiError('auth_error', 'Wrong login / password',
                             'wrong login {}'.format(login))
        password = mw_api.get_data_param_by_name('password', str)
        db = request.env.cr.dbname
        try:
            request.env['res.users'].sudo().check(db, user.id, password)
        except Exception as e:
            raise MwApiError('auth_error', 'Wrong phone / password', e)
        env = odoo.api.Environment(
            request.env.cr, user.id, request.env.context)
        env['res.users.log'].create({})
        token = request.env['mw.api.token'].sudo().search([('user_id', '=', user.id)], limit=1)
        token.unlink()
        return mw_api.ok_response(msg=_('Token has been successfully deleted'))
