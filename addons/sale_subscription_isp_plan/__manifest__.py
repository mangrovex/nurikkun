# Copyright 2025 Manexware S.A.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

{
    "name": "Suscripciones · Planes de internet",
    "summary": "Planes, quintiles y gestión de servicios de suscripción ISP con SmartOLT",
    "version": "20.0.1.1.0",
    "license": "AGPL-3",
    "author": "mangrovex",
    "category": "Subscription",
    "website": "https://mangrovex.github.io/nurikkun",
    "depends": ["sale", "sale_subscription", "connector_smartolt"],
    "data": [
        "security/ir.access.csv",
        "data/cc_isp_quintil_data.xml",
        "views/cc_isp_quintil_views.xml",
        "views/cc_isp_plan_views.xml",
        "views/sale_order_views.xml",
        "views/cc_isp_menu.xml",
    ],
    "maintainer": "Manexware",
    "images": ["static/description/banner.png", "static/description/icon.png"],
    "installable": True,
    "application": False,
    "auto_install": False,
}
