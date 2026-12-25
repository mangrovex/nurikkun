# -*- coding: utf-8 -*-
{
    "name": "Smart OLT Connector",
    "summary": "Configure SmartOLT access and test ONU operations",
    "author": "Manexware",
    "website": "https://www.manexware.com",
    "category": "Uncategorized",
    "version": "20.0.1.0.0",
    "license": "LGPL-3",
    "depends": ["base", "mail"],
    "data": [
        "security/ir.access.csv",
        "views/res_company_views.xml",
        "wizards/smartolt_test_wizard.xml",
        "views/smartolt_connector_menu.xml",
    ],
    "maintainer": "Manexware",
    "installable": True,
    "application": False,
    "auto_install": False,
}
