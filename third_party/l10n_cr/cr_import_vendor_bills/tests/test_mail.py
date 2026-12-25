from odoo.addons.account.tests.common import AccountTestInvoicingCommon
from odoo.tests import tagged


@tagged('post_install', '-at_install')
class TestVendorXml(AccountTestInvoicingCommon):
    def test_xml_import_and_duplicate(self):
        company = self.env.company
        self.env.ref('base.CRC').active = True
        company.with_context(no_vat_validation=True).vat = '3101000000'
        company.import_bill_journal_id = self.company_data['default_journal_purchase']
        company.import_bill_account_id = self.company_data['default_account_expense']
        self.partner_a.with_context(no_vat_validation=True).vat = '3101000001'
        key = '506' + '0' * 47
        xml = f"""<FacturaElectronica xmlns="https://cdn.comprobanteselectronicos.go.cr/xml-schemas/v4.4/facturaElectronica">
            <Clave>{key}</Clave><NumeroConsecutivo>00100001010000000001</NumeroConsecutivo>
            <FechaEmision>2026-01-01T08:00:00-06:00</FechaEmision>
            <Emisor><Nombre>Prueba</Nombre><Identificacion><Tipo>02</Tipo><Numero>3101000001</Numero></Identificacion>
            <CorreoElectronico>prueba@example.com</CorreoElectronico></Emisor>
            <Receptor><Identificacion><Numero>3101000000</Numero></Identificacion></Receptor>
            <DetalleServicio><LineaDetalle><NumeroLinea>1</NumeroLinea><Cantidad>1</Cantidad>
            <UnidadMedida>Unid</UnidadMedida><Detalle>Servicio</Detalle><PrecioUnitario>100</PrecioUnitario>
            <MontoTotal>100</MontoTotal><SubTotal>100</SubTotal></LineaDetalle></DetalleServicio>
            <ResumenFactura><TotalComprobante>100</TotalComprobante></ResumenFactura>
        </FacturaElectronica>""".encode()
        attachment = self.env['mail.thread']._Attachment('fe.xml', xml, {})
        for _ in range(2):
            self.env['fetchmail.server']._import_cr_message({'attachments': [attachment]}, company)
        bill = self.env['account.move'].search([('number_electronic', '=', key)])
        self.assertEqual(len(bill), 1)
        self.assertEqual(bill.partner_id, self.partner_a)
        self.assertEqual(bill.amount_total, 100)
        self.assertEqual(bill.xml_supplier_approval.content, xml)
