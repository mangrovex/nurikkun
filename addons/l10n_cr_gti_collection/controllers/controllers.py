from odoo import http
from odoo.http import request

from .invoice import InvoiceImpl


class GtiEndpointController(http.Controller):
    _methods = {
        "ConsultaFactura": "consulta_factura",
        "ConsultaNombre": "consulta_nombre",
        "ConsultaRubros": "consulta_rubros",
        "Pagar": "pagar",
        "Reversar": "reversar",
    }

    @http.route(
        "/api/Conectividad/<string:operation>",
        type="http",
        auth="public",
        methods=["POST"],
        csrf=False,
        save_session=False,
    )
    def connectivity(self, operation, **kwargs):
        if operation not in self._methods:
            return request.not_found()
        params = request.httprequest.get_json(silent=True)
        if not isinstance(params, dict):
            return request.make_json_response(5, status=400)
        method = getattr(InvoiceImpl(), self._methods[operation])
        return request.make_json_response(method(request.httprequest.headers, params, request.env))
