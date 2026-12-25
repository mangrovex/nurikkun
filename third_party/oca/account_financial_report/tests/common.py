# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from odoo.addons.account.tests.common import AccountTestInvoicingCommon


class ReportInvoicingCommon(AccountTestInvoicingCommon):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # FE-CR adds required fields to the invoice form when installed.
        if "state_tributacion" in cls.env["account.move"]._fields:
            activity = cls.env.ref("cr_electronic_invoice.activity_101001")
            cls.env.company.activity_id = activity
            partners = cls.partner_a | cls.partner_b
            partners.activity_id = activity
            partners.payment_methods_id = cls.env.ref(
                "cr_electronic_invoice.PaymentMethods_1"
            )
