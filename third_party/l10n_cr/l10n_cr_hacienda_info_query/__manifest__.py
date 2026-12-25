{
    "name": "Consultar Información de Clientes en Hacienda Costa Rica",
    'version': '20.0.1.0.0',
    'author': 'Singulary',
    'license': 'AGPL-3',
    'website': 'https://singulary.online',
    'category': 'Hidden',
    "summary": """Consultar Nombre de Clientes en Hacienda Costa Rica""",
    "description": """Actualización automática de nombre de clientes a partir del API de Hacienda""",
    "depends": [
        'base',
        'contacts',
        'base_setup',
        'l10n_cr_country_codes'
    ],
    "data": [
        'views/res_config_settings_views.xml',
        'data/res_config_settings.xml'
    ],
    "installable": True
}
