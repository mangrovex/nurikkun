{
    'name': 'Manexware Odoo API',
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
        'mw_mixin', 'mail',
    ],

    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',

        'views/api_main_menu_views.xml',

        'views/api_log_views.xml',
        'views/api_token_views.xml',
        'views/api_key_views.xml',
        'views/res_config_settings_views.xml',
        'views/res_users_views.xml',
    ],

    'installable': True,
}
