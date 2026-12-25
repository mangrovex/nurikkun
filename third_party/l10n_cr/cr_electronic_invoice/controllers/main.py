import io
import zipfile
from pathlib import PurePath

from odoo import http
from odoo.http import request
from odoo.http.stream import content_disposition


class Binary(http.Controller):
    @http.route('/web/binary/download_document', type='http', auth='user', methods=['GET'])
    def download_document(self, invoice_id, **kwargs):
        if not invoice_id.isdecimal():
            return request.not_found()
        invoice = request.env['account.move'].browse(int(invoice_id)).exists()
        if not invoice or not invoice.has_access('read'):
            return request.not_found()
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, 'w', zipfile.ZIP_DEFLATED) as archive:
            for field in ('xml_comprobante', 'xml_respuesta_tributacion'):
                document = invoice[field]
                if document:
                    filename = PurePath(invoice[f'fname_{field}'] or f'{field}.xml').name
                    archive.writestr(filename, document.content)
            if not archive.namelist():
                return request.not_found()
        return request.make_response(stream.getvalue(), headers=[
            ('Content-Type', 'application/zip'),
            ('Content-Disposition', content_disposition(f'factura-{invoice.id}.zip')),
            ('Cache-Control', 'private, no-store'),
        ])
