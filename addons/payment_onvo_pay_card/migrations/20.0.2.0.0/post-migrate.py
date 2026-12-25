from odoo import SUPERUSER_ID, api


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    providers = (
        env["payment.provider"]
        .with_context(active_test=False)
        .search([("code", "=", "onvopaycard")])
    )
    providers.write(
        {
            "inline_form_view_id": False,
            "redirect_form_view_id": env.ref("payment.generic_redirect_form").id,
        }
    )
