from unittest.mock import patch

from odoo.addons.account.tests.common import AccountTestInvoicingCommon
from odoo.tests import HttpCase, tagged
from odoo.tests.common import TransactionCase

from ..controllers.invoice import InvoiceImpl


class TestGti(TransactionCase):
    def test_missing_credentials(self):
        api = InvoiceImpl()
        self.assertEqual(api.pagar({}, {}, self.env), 4)
        self.assertEqual(api.reversar({}, {}, self.env), 4)

    def test_pending_invoices(self):
        self.assertFalse(InvoiceImpl()._open_invoices(self.env, self.env.company.partner_id))


class TestGtiPayment(AccountTestInvoicingCommon):
    def test_payment_and_reversal(self):
        currency = self.env.ref("base.CRC")
        currency.active = True
        self.company_data["default_journal_bank"].code = "GTI"
        self.partner_a.with_context(no_vat_validation=True).vat = "TESTGTI"
        invoice = self.init_invoice(
            "out_invoice", partner=self.partner_a, amounts=[25], currency=currency, post=True
        )
        api = InvoiceImpl()
        params = {
            "Cliente": 1,
            "Contrato": 1,
            "IdDeudor": self.partner_a.vat,
            "Factura": invoice.name,
            "Periodo": api.get_period(invoice),
            "Banco": "1",
            "Agencia": "2",
            "Monto": invoice.amount_residual,
            "NotaCredito": 123,
        }
        self.assertFalse(api._open_invoices(self.env, self.partner_a))
        self.env["ir.config_parameter"].sudo().set_bool(
            f"l10n_cr_gti_collection.accept_posted_{self.env.company.id}", True
        )
        with patch.object(api, "auth", return_value=self.env):
            if "state_tributacion" in invoice._fields:
                invoice.state_tributacion = "rechazado"
                self.assertEqual(api.pagar({}, params, self.env), 3)
                invoice.state_tributacion = "aceptado"
            self.assertEqual(api.pagar({}, params, self.env), 0)
            self.assertEqual(invoice.amount_residual, 0)
            self.assertEqual(api.reversar({}, params, self.env), 0)
            self.assertGreater(invoice.amount_residual, 0)


@tagged("post_install", "-at_install")
class TestGtiHttp(HttpCase):
    def test_plain_json(self):
        response = self.url_open("/api/Conectividad/Pagar", json={"Cliente": 1})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), 4)
