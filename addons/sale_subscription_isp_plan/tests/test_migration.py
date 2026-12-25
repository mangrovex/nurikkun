from odoo.tests.common import TransactionCase


class TestPlan(TransactionCase):
    def test_plan_recalculation(self):
        product = self.env["product.product"].create(
            {
                "name": "Plan",
                "type": "service",
                "default_code": "simple",
                "taxes_id": [(5, 0, 0)],
            }
        )
        duo = self.env["product.product"].create(
            {
                "name": "Plan DUO",
                "type": "service",
                "default_code": "duo",
                "taxes_id": [(5, 0, 0)],
            }
        )
        period = self.env["sale.subscription.plan"].create({"name": "Test"})
        plan = self.env["cc.isp.plan"].create(
            {"name": "Internet", "amount": 50, "amount_duo": 80, "internet_percent": 100}
        )
        order = self.env["sale.order"].create(
            {
                "partner_id": self.env.company.partner_id.id,
                "plan_id": period.id,
                "plan_flag": True,
                "plan_type": "simple",
                "plan_isp_id": plan.id,
            }
        )
        order.action_create_order_line()
        order.action_create_order_line()
        self.assertEqual(order.order_line.product_id, product)
        self.assertEqual(order.order_line.price_unit, 50)

        line = order.order_line
        order.plan_type = "duo"
        order.action_create_order_line()
        self.assertEqual(order.order_line, line)
        self.assertEqual(line.product_id, duo)
        self.assertEqual(line.price_unit, 80)
