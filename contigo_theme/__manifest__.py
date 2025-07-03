###################################################################################
#
#    Copyright (c) 2017-today MuK IT GmbH.
#
#    This file is part of MuK Backend Theme
#    (see https://mukit.at).
#
#    License LGPL-3.0 or later (http://www.gnu.org/licenses/lgpl).
#
###################################################################################

{
    'name': 'Contigo Backend Theme',
    'summary': 'Odoo Community Backend Theme',
    "version": "17.0.1.0.0",
    'category': 'Themes/Backend', 
    'license': 'LGPL-3', 
    'author': 'MuK IT',
    'website': 'http://www.manexware.com',
    'live_test_url': 'https://demo.manexware.com',
    'contributors': [
        'Enrique Pérez <enrique.perez@manexware.com>',
    ],
    'depends': [
        'base_setup',
        'web_editor',
        'mail',
    ],
    'data': [
        'templates/webclient.xml',
        'views/res_config_settings.xml',
        'views/res_users.xml',
    ],
    'assets': {
        'web._assets_primary_variables': [
            (
                'after', 
                'web/static/src/scss/primary_variables.scss', 
                'contigo_theme/static/src/colors.scss'
            ),
        ],
        'web._assets_backend_helpers': [
            'contigo_theme/static/src/variables.scss',
            'contigo_theme/static/src/mixins.scss',
        ],
        'web.assets_backend': [
            'contigo_theme/static/src/core/**/*.xml',
            'contigo_theme/static/src/core/**/*.scss',
            'contigo_theme/static/src/core/**/*.js',
            'contigo_theme/static/src/webclient/**/*.xml',
            'contigo_theme/static/src/webclient/**/*.scss',
            'contigo_theme/static/src/webclient/**/*.js',
            'contigo_theme/static/src/views/**/*.scss',
        ],
    },
    'images': [
        'static/description/banner.png',
        'static/description/theme_screenshot.png'
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
    'uninstall_hook': '_uninstall_cleanup',
}
