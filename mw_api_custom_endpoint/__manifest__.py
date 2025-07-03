{
    'name': 'Custom API controller',
    "version": "17.0.1.0.0",
    'license': 'LGPL-3',
    'category': 'Extra Tools',

    'author': 'Manexware S.A.',
    'website': 'https://manexware.com/',

    'images': [
        'static/description/cover.png',
        'static/description/icon.png',
    ],

    'depends': [
        'mw_api',
    ],

    'data': [
        'security/ir.model.access.csv',

        'data/ir.cron.xml',
        'views/custom_endpoint_views.xml',
    ],

    'installable': True,
}
