# Desarrollado por FacturaOdooCR.com
from odoo import http
from odoo.addons.payment.controllers.payment_status import PaymentStatus


class OnvopayCardController(http.Controller):
    @http.route("/payment/onvopaycard/s2s/create_json_3ds", type="jsonrpc", auth="public", methods=["POST"])
    def onvopaycard_s2s_create_json_3ds(self, reference, **kwargs):
        # Only the server-side checkout session identifies the transaction and customer.
        tx = PaymentStatus()._get_monitored_transaction().try_lock_for_update()
        if not tx or tx.reference != reference or tx.provider_code != "onvopaycard" or tx.state != "draft":
            return {"success": False}
        tx._ensure_provider_is_active()
        if (
            not tx.is_live
            or not tx.provider_id.is_live
            or tx.env["payment.data"].search_count([("transaction_id", "=", tx.id)])
        ):
            return {"success": False}
        data = {key: kwargs.get(key) for key in ("cc_number", "cc_holder_name", "cc_expiry", "cc_cvc")}
        data.update(reference=tx.reference, partner_id=tx.partner_id.id)
        method = tx.provider_id._onvopaycard_payment_process(data)
        if not method:
            return {"success": False}
        tx._onvo_charge(method)
        return {"success": True}
