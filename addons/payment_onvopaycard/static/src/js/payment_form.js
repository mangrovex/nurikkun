import { PaymentForm } from "@payment/interactions/payment_form";
import { rpc } from "@web/core/network/rpc";
import { _t } from "@web/core/l10n/translation";
import { patch } from "@web/core/utils/patch";

patch(PaymentForm.prototype, {
    async _prepareInlineForm(providerId, code, optionId, method, flow) {
        if (code !== "onvopaycard" || flow === "token") {
            return super._prepareInlineForm(...arguments);
        }
        this._setPaymentFlow("direct");
    },

    async _processDirectFlow(code, optionId, method, values) {
        if (code !== "onvopaycard") {
            return super._processDirectFlow(...arguments);
        }
        const radio = this.el.querySelector('input[name="o_payment_radio"]:checked');
        const form = this._getInlineForm(radio);
        const data = { reference: values.reference };
        for (const name of ["cc_number", "cc_holder_name", "cc_expiry", "cc_cvc"]) {
            const input = form.querySelector(`[name="${name}"]`);
            data[name] = input.value.trim();
            if (!data[name]) {
                input.classList.add("is-invalid");
                input.focus();
                this._enableButton();
                return;
            }
        }
        try {
            const result = await rpc("/payment/onvopaycard/s2s/create_json_3ds", data);
            if (result.success) {
                window.location.assign("/payment/status");
                return;
            }
        } catch {
            // Avoid displaying provider or card details in the browser.
        }
        this._displayErrorDialog(_t("No se pudo procesar el pago."));
        this._enableButton();
    },
});
