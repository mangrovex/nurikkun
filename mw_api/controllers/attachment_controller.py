import base64
import logging

from odoo import http
from odoo.addons.http_routing.models.ir_http import slugify_one
from odoo.addons.web.controllers.main import Binary
from odoo.http import request

from .controller_base import mw_api_wrapper, MwApiError

_logger = logging.getLogger(__name__)

content_route = [
    '/mw_api/image/<string:model>/<int:img_id>/<string:field>',
    '/mw_api/image/<string:model>/<int:img_id>/<string:field>/<string:unique>',
    '/mw_api/image/<int:img_id>',
    '/mw_api/image/<int:img_id>/<string:filename>',
    '/mw_api/image/<int:img_id>-<string:unique>',
    '/mw_api/image/<int:img_id>-<string:unique>/<string:filename>',
]


class AttachmentController(http.Controller):

    @http.route(route=content_route, type='http', auth='public')
    @mw_api_wrapper(api_key=False, token=False, paginate=False,
                    get_json=False, )
    def content_image(self, mw_api, model='ir.attachment', field='datas',
                      img_id=None, **kw):
        self.check_api_key(mw_api=mw_api)
        if model == 'ir.attachment':
            domain = [('id', '=', img_id)]
        else:
            domain = [('res_id', '=', img_id), ('res_model', '=', model),
                      ('res_field', '=', field), ]
        attachment = request.env['ir.attachment'].sudo().search(
            domain, limit=1, order='create_date DESC')
        if not attachment:
            raise MwApiError('file_error', 'No file with this id')
        res = Binary.content_common(
            request, id=attachment.id, filename=attachment.name,
            filename_field='name',
            access_token=attachment.generate_access_token()[0])
        res.headers['Content-Disposition'] = \
            'attachment; %s' % slugify_one(attachment.name)
        return res

    @http.route(route='/mw_api/attachment', methods=['POST'],
                auth='public', csrf=False, type='http', )
    @mw_api_wrapper(api_key=False, token=False, paginate=False,
                    get_json=False, )
    def post_file(self, mw_api, **kw):
        self.check_api_key(mw_api=mw_api)
        file = mw_api.get_param_by_name(kw, 'file')
        name = str(file.filename)
        file = base64.b64encode(file.read())
        attachment = request.env['ir.attachment'].sudo().create({
            'name': name, 'datas': file})
        file_url = request.httprequest.host_url[:-1] + attachment.local_url
        data = {'fileUrl': file_url, 'id': attachment.id,
                'originalFileName': name, 'sizeKb': attachment.file_size, }
        return mw_api.data_response(data)

    @http.route(route='/mw_api/attachment/<int:file_id>', methods=['GET'],
                auth='public', csrf=False, type='http', )
    @mw_api_wrapper(api_key=False, token=False, paginate=False,
                    get_json=False, )
    def get_file(self, mw_api, file_id, **kw):
        self.check_api_key(mw_api=mw_api)
        attachment = request.env['ir.attachment'].sudo().search(
            [('id', '=', file_id)], limit=1)
        if not attachment.id:
            raise MwApiError(
                'file_error', 'File with FileID is missing from the system')
        file_url = request.httprequest.host_url[:-1] + attachment.local_url
        # fileUrl = '/api/'.join(fileUrl.split('/web/'))
        return mw_api.data_response(
            {'fileUrl': file_url, 'fileData': str(attachment.datas)})

    @staticmethod
    def check_api_key(mw_api):
        api_key_attachment_required = request.env['ir.config_parameter'].sudo(
        ).get_param(key='mw_api.mw_api_key_attachment_required')
        if api_key_attachment_required:
            for k, v in request.env['mw.api.key'].sudo().get_api_key().items():
                setattr(mw_api, k, v)
            if mw_api.api_key:
                mw_api.log.login = mw_api.api_key.name
            if not mw_api.allowed_api_key_ip:
                raise MwApiError(
                    'auth_error', 'No API-key were given or given wrong one '
                                  'or not allowed request source ip')
