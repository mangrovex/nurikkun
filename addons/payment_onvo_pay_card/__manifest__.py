# -*- coding: utf-8 -*-
# Desarrollado por FacturaOdooCR.com

{
    "name": "ONVO PAY - Tarjetas (Costa Rica)",
    "version": "20.0.2.0.0",
    "summary": "Cobros con tarjetas Visa, Mastercard y American Express mediante ONVO",
    "license": "OPL-1",
    "author": "FacturaOdooCR.com",
    "maintainer": "mangrovex",
    "website": "https://mangrovex.github.io/nurikkun",
    "category": "Payment",
    "depends": ["l10n_cr", "payment_onvo_pay_api", "account_payment", "website_sale"],
    "data": [
        "views/account_move_views.xml",
        "views/payment_acquirer_view.xml",
        "views/payment_transaction_view.xml",
        "views/payment_token_views.xml",
        "views/report_invoice.xml",
        "views/res_company_views.xml",
        "data/email.xml",
        "data/ir_cron_data.xml",
        "data/mail_template_data.xml",
        "data/payment_acquirer_data.xml",
    ],
    "images": ["static/description/banner.png", "static/description/icon.png"],
    "installable": True,
    "auto_install": False,
    "application": False,
    "post_init_hook": "post_init_hook",
    "uninstall_hook": "uninstall_hook",
}
