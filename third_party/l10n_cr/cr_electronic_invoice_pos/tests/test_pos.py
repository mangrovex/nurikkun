from odoo.addons.point_of_sale.tests.common import CommonPosTest
from odoo.tests import tagged


@tagged('post_install', '-at_install')
class TestPosCR(CommonPosTest):
    def test_cash_ticket(self):
        config = self.pos_config_usd
        config.company_id.with_context(no_vat_validation=True).write({
            'invoice_is_electronic': True,
            'frm_ws_ambiente': 'api-stag',
            'identification_id': self.env.ref('cr_electronic_invoice.Identificationtype_02').id,
            'vat': '3101000000',
            'phone': '+50622222222',
        })
        config.default_partner_id = self.env.ref('cr_electronic_invoice_pos.partner_cash_customer')
        config.journal_id.TE_sequence_id = self.env['ir.sequence'].create({
            'name': 'Prueba TE', 'padding': 10,
        })
        self.cash_payment_method.account_payment_method_id = self.env.ref(
            'cr_electronic_invoice.PaymentMethods_1'
        )
        product = self.env['product.product'].create({
            'name': 'Servicio', 'list_price': 10, 'type': 'service', 'available_in_pos': True,
        })
        order, _refund = self.create_backend_pos_order({
            'line_data': [{'product_id': product.id, 'qty': 1}],
            'payment_data': [{'payment_method_id': self.cash_payment_method.id}],
        })
        order._generate_order_invoice()
        self.assertEqual(order.account_move.state, 'posted')
        self.assertEqual(order.tipo_documento, 'TE')
        self.assertEqual(len(order.number_electronic), 50)
        self.assertEqual(order.sequence, order.number_electronic[21:41])
        self.assertIn(order.number_electronic, order.order_receipt_generate_html())
        order._generate_order_invoice()
        self.assertEqual(config.journal_id.TE_sequence_id.number_next_actual, 2)
