# Copyright 2025 Manexware S.A. (https://www.manexware.com).
# @author Manuel vega Ulloa <manuel.vega@manexware.com>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

{
    "name": "Costa Rica · SMS con SNGCR",
    "summary": "Send sms using SNGCR",
    "version": "20.0.1.2.0",
    "category": "SMS",
    "website": "https://mangrovex.github.io/nurikkun",
    "author": "mangrovex",
    "maintainers": ["mangrovex"],
    "license": "AGPL-3",
    "application": False,
    "images": ["static/description/banner.png", "static/description/icon.png"],
    "installable": True,
    "depends": ["sms", "erabu_iap"],
    "data": ["views/iap_account_view.xml"],
    "maintainer": "Manexware",
    "auto_install": False,
}
