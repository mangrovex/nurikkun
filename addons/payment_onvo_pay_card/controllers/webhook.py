import json

from odoo import http
from odoo.exceptions import ValidationError
from odoo.http import request
from odoo.addons.payment_onvo_pay_api.services.client import valid_signature


class OnvopayCardController(http.Controller):
    @http.route(
        "/payment/onvopaycard/webhook/<int:provider_id>",
        type="http",
        auth="public",
        methods=["POST"],
        csrf=False,
        save_session=False,
        max_content_length=262144,
    )
    def webhook(self, provider_id):
        body = request.httprequest.get_data()
        if len(body) > 262144:
            return request.make_response("", status=413)
        provider = (
            request.env["payment.provider"]
            .sudo()
            .search(
                [
                    ("id", "=", provider_id),
                    ("code", "=", "onvopaycard"),
                    ("active", "=", True),
                ],
                limit=1,
            )
        )
        signature = request.httprequest.headers.get("X-Onvo-Signature", "")
        if not provider or not valid_signature(
            body, signature, provider.onvopaycard_webhook_secret
        ):
            return request.make_response("", status=403)
        try:
            event = json.loads(body)
        except (ValueError, RecursionError):
            return request.make_response("", status=400)
        if not isinstance(event, dict):
            return request.make_response("", status=400)
        if event.get("type") != "checkout_session.succeeded":
            return request.make_response("", status=200)
        data = event.get("data")
        obj = data.get("object") if isinstance(data, dict) else None
        if (
            not isinstance(obj, dict)
            or obj.get("object") != "checkout_session"
            or not isinstance(obj.get("id"), str)
            or not obj["id"]
            or event.get("mode") != ("live" if provider.is_live else "test")
        ):
            return request.make_response("", status=400)
        # Only the API can attest to payment. The signed event triggers reconciliation.
        tx = (
            request.env["payment.transaction"]
            .sudo()
            .search(
                [
                    ("provider_id", "=", provider.id),
                    ("onvo_session_id", "=", obj["id"]),
                ],
                limit=1,
            )
        )
        if tx:
            if not tx.try_lock_for_update():
                return request.make_response("", status=503)
            try:
                tx._onvo_sync()
            except ValidationError:
                return request.make_response("", status=503)
        return request.make_response("", status=200)
