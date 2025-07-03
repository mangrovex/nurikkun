# -*- coding: utf-8 -*-
{
    'name': 'Cable Caribe',
    'version': '1.0',
    'summary': 'Brief description of the module',
    'description': '''
                           Detailed description of the module
                       ''',
    'category': 'Uncategorized',
    'author': 'Manexware S.A.',
    'website': 'www.manexware.com',
    'maintainer': 'Manexware S.A.',
    'depends': ['base', 'mail', 'sale', 'cr_electronic_invoice', 'contract'],
    'data': [
        'security/ir.model.access.csv',
        'data/cron.xml',
        'views/cable_caribe_sample_views.xml',
        'views/cable_caribe_plan.xml',
        'views/cable_caribe_quintil.xml',
        'views/cable_caribe_sale.xml',
        'views/cable_caribe_taxes.xml',
        'views/proration_contract.xml',
        'views/report_invoice_document.xml',
        'views/contract_views.xml',
        'views/cable_caribe_menu.xml'

    ],
    'license': 'LGPL-3',
    'installable': True,
    'application': False,
    'auto_install': False,
}
