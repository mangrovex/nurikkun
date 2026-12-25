from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestCurrencySettings(TransactionCase):
    def test_settings_without_exchange_source(self):
        params = self.env['ir.config_parameter']
        params.search([('key', '=', 'exchange_source')]).unlink()
        settings = self.env['res.config.settings'].create({})
        self.assertEqual(settings.exchange_source, 'disabled')

    def test_saved_exchange_source(self):
        params = self.env['ir.config_parameter']
        for source in ('', 'disabled', 'bccr', 'hacienda'):
            with self.subTest(source=source):
                params.set_str('exchange_source', source)
                defaults = self.env['res.config.settings'].default_get(['exchange_source'])
                self.assertEqual(defaults['exchange_source'], source or 'disabled')
