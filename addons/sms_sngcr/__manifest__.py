# Copyright 2025 Manexware S.A. (https://www.manexware.com).
# @author Manuel vega Ulloa <manuel.vega@manexware.com>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

{
    "name": "Sms SNGCR",
    "summary": "Send sms using SNGCR",
    "version": "20.0.1.0.0",
    "category": "SMS",
    "website": "https://www.manexware.com",
    "author": "Manexware",
    "maintainers": ["mangrovex"],
    "license": "AGPL-3",
    "application": False,
    "installable": True,
    "depends": ["sms", "iap"],
    "data": ["views/iap_account_view.xml"],
    "maintainer": "Manexware",
    "auto_install": False,
}
