def migrate(cr, version):
    # The standalone gateway used "iap" before sharing the provider selector.
    cr.execute("UPDATE iap_account SET provider = 'odoo' WHERE provider = 'iap'")
