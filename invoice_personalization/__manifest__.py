{
    'name': 'Invoice Personalization',
    'version': '17.0.1.0.0',
    'category': 'Reporting',
    'summary': 'Personalización de facturas con imágenes de cabecera y pie de página',
    'description': """
        Este módulo permite personalizar las facturas.
    """,
    'author': 'Manuel Vega Ulloa',
    "depends": ["web", "base"],
    "data": [
        "views/document_layout.xml",
        "templates/report_templates.xml",
        "data/report_layout.xml",
    ],
    "assets": {
        "web.report_assets_common": [
            "/invoice_personalization/static/src/scss/style.scss",
        ],
    },
    'license': 'LGPL-3',
    'installable': True,
    'application': False,
    'auto_install': False,
}
