# Copyright 2025 Manexware S.A.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

{
    "name": "ISP Subscription Automation",
    "summary": "Planes, quintiles y gestión de servicios de suscripción ISP con SmartOLT",
    "version": "20.0.1.0.0",
    "license": "AGPL-3",
    "author": "Manexware",
    "category": "Subscription",
    "website": "https://www.manexware.com",
    "depends": ["sale", "sale_subscription", "smartolt_connector"],
    "data": [
        "security/ir.access.csv",
        "data/cc_isp_quintil_data.xml",
        "views/cc_isp_quintil_views.xml",
        "views/cc_isp_plan_views.xml",
        "views/sale_order_views.xml",
        "views/cc_isp_menu.xml",
    ],
    "maintainer": "Manexware",
    "installable": True,
    "application": False,
    "auto_install": False,
}
