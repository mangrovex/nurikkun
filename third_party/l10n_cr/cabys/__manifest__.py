{
    'name': "Catálogo de bienes y servicios para uso tributario y Cuentas Nacionales",

    'summary': "Catálogo de bienes y servicios para uso tributario y Cuentas Nacionales",
    'author': 'info@fakturacion.com',
    'website': "https://github.com/odoocr/cabys",
    'category': 'Account',
    'version': '20.0.1.0.0',
    'license': 'OPL-1',
    'depends': [
        'base',
        'account',
        'product',
    ],
    'data': [
        'views/cabys_producto_views.xml',
        'data/pharmaceutical_forms_data.xml',
        'views/pharmaceutical_form_views.xml',
        'views/cabys_views.xml',
        'views/product_product_views.xml',
        'views/product_template_views.xml',
        'views/product_category_views.xml',
        'views/res_company_views.xml',
        'wizard/cabys_catalog_import_wizard.xml',
        'security/ir.access.csv',
    ],
    'external_dependencies': {
        "python": [
            'pandas',
            'openpyxl',
        ],
    },
    'installable': True,
}
