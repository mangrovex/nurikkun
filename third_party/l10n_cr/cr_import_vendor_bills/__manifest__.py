# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.
{
    'name': 'Importador de Facturas de Proveedores',
    'version': '20.0.1.0.1',
    'category': 'Vendor Bills',
    'author': 'Singulary',
    'license': 'AGPL-3',
    'website': '',
    'summary': 'Import Vendor Bills from incoming mail server',

    'description': """

    """,

    # any module necessary for this one to work correctly
    'depends': ['cr_electronic_invoice', 'mail'],

    # always loaded
    'data': [

        'views/res_company_views.xml',
        'views/account_move.xml'
    ],
    'installable': True,


}
