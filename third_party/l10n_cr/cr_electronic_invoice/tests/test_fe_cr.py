from odoo.addons.account.tests.common import AccountTestInvoicingCommon
from odoo.tests import tagged


@tagged('post_install', '-at_install')
class TestElectronicInvoiceCR(AccountTestInvoicingCommon):
    def test_post_batch_without_submission(self):
        self.env.company.frm_ws_ambiente = 'disabled'
        moves = self.init_invoice('out_invoice', amounts=[30]) | self.init_invoice(
            'out_invoice', amounts=[50]
        )
        moves.action_post()
        self.assertEqual(moves.mapped('state'), ['posted', 'posted'])
        self.assertFalse(any(moves.mapped('number_electronic')))

    def test_vendor_document_and_qr(self):
        from odoo.tools import BinaryBytes

        move = self.init_invoice('out_invoice', amounts=[50], post=True)
        move.write({
            'number_electronic': '5' * 50,
            'xml_comprobante': BinaryBytes(b'<FacturaElectronica/>', filename='fe.xml'),
        })
        attachments = self.env['account.move.send']._get_invoice_extra_attachments(move)
        self.assertIn(b'<FacturaElectronica/>', [a.raw.content for a in attachments])
        self.assertTrue(move.qr_image.content.startswith(b'\x89PNG'))
        self.assertTrue(move.action_invoice_sent())

    def test_disabled_cron(self):
        self.env.company.frm_ws_ambiente = 'disabled'
        self.env['account.move']._send_invoices_to_hacienda()
        self.env['res.company']._cron_send_email_notifications()

    def test_catalog_search(self):
        item = self.env['cabys.producto'].create({'codigo': '1234567890123', 'name': 'Prueba'})
        results = self.env['cabys.producto'].name_search('1234567890123')
        self.assertIn((item.id, item.display_name), results)
        self.assertIn('Prueba', item.display_name)

    def test_contact_location(self):
        neighborhood = self.env.ref('l10n_cr_country_codes.neighborhood_Amón_Carmen_San_José_SJ')
        district = neighborhood.district_id
        partner = self.env['res.partner'].new({
            'state_id': district.county_id.state_id.id,
            'county_id': district.county_id.id,
            'district_id': district.id,
        })
        partner._calculate_postal_code()
        self.assertEqual(partner.zip, '10101')
        self.assertEqual(partner.limpiar_cedula('3-101-000000'), '3101000000')

    def test_currency_rates(self):
        currency = self.env.ref('base.CRC')
        currency.active = True
        rates = self.env['res.currency.rate'].create([
            {'currency_id': currency.id, 'name': '2025-03-01', 'rate': 500, 'rate_2': 495},
            {'currency_id': currency.id, 'name': '2025-03-02', 'rate': 501, 'rate_2': 496},
        ])
        for rate, expected in zip(rates, [495, 496]):
            self.assertAlmostEqual(rate.original_rate_2, expected)


@tagged('post_install', '-at_install')
class TestCostaRicaTaxes(AccountTestInvoicingCommon):
    country_code = 'CR'
    chart_template = 'cr'

    def test_tax_country(self):
        for number in range(29, 33):
            tax = self.env['account.chart.template'].ref(f'fe_cr_iva_tax_{number}')
            self.assertEqual(tax.company_id, self.env.company)
            self.assertEqual(tax.country_id, self.env.ref('base.cr'))
            self.assertEqual(tax.tax_group_id.country_id, tax.country_id)
