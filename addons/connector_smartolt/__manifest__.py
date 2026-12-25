# -*- coding: utf-8 -*-
{
    "name": "SmartOLT · Gestión de redes ópticas",
    "summary": "Configure SmartOLT access and test ONU operations",
    "author": "mangrovex",
    "website": "https://mangrovex.github.io/nurikkun",
    "category": "Uncategorized",
    "version": "20.0.1.1.0",
    "license": "LGPL-3",
    "depends": ["base", "mail"],
    "data": [
        "security/ir.access.csv",
        "views/res_company_views.xml",
        "wizards/smartolt_test_wizard.xml",
        "views/smartolt_connector_menu.xml",
    ],
    "maintainer": "Manexware",
    "images": ["static/description/banner.png", "static/description/icon.png"],
    "installable": True,
    "application": False,
    "auto_install": False,
}
