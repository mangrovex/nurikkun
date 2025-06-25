# Copyright 2025 Manexware S.A.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

{
    'name': 'Caribe Plans',
    'summary': """Módulo para definir planes de ventas, con esta información se genera las lineas del pedido""",
    'version': '17.0.1.0.0',
    'license': 'AGPL-3',
    'author': 'Manexware S.A.',
    'website': 'www.manexware.com',
    'depends': ['base',
                'mail',
                'sale'
                ],
    'data': [
        'security/ir.model.access.csv',
        'data/caribe_quintil.xml',
        'data/caribe_plan.xml',
        'data/caribe_taxes.xml',
        'views/caribe_quintil.xml',
        'views/caribe_plan.xml',
        'data/caribe_taxes.xml',
        'views/caribe_sale.xml',
        'views/caribe_menu.xml',
    ],
    'demo': [
    ],
}
