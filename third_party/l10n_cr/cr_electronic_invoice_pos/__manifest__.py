{
    'name': 'Facturación electrónica Costa Rica POS',
    'version': '20.0.1.0.0',
    'author': 'Singulary',
    'license': 'AGPL-3',
    'website': 'https://singulary.online',
    'category': 'Account',
    'description':
    '''
    Facturación electronica POS Costa Rica.
    ''',
    'depends': [
        'cr_electronic_invoice',
        'point_of_sale',
        'l10n_cr_hacienda_info_query'
    ],
    'data': [
        'data/res.partner.csv',
        'views/res_config_settings_view.xml',
        'views/pos_payment_method_form.xml',
        'views/pos_order_receipt.xml',
    ],
    'installable': True,
}
