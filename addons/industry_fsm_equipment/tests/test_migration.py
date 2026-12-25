from odoo.exceptions import UserError
from odoo.tests.common import TransactionCase


class TestEquipment(TransactionCase):
    def test_installation_and_delivery(self):
        customer = self.env["res.partner"].create({"name": "ISP Customer"})
        order = self.env["sale.order"].create({"partner_id": customer.id})
        task = order._create_installation_task()
        self.assertEqual(task, order._create_installation_task())
        product = self.env["product.product"].create({"name": "ONU"})
        equipment = self.env["fsm.equipment"].create(
            {
                "name": "NURI01",
                "code": "AABB",
                "partner_id": customer.id,
                "subscription_id": order.id,
                "product_id": product.id,
            }
        )
        self.assertIn(equipment.id, [r[0] for r in equipment.name_search("AABB")])
        task.subscription_device_id = equipment
        task.action_create_device_delivery()
        self.assertEqual(equipment.picking_id.move_ids.product_id, product)
        with self.assertRaises(UserError):
            task.action_create_device_delivery()

    def test_material(self):
        task = self.env["project.task"].create({"name": "Test", "partner_id": self.env.company.partner_id.id})
        product = self.env["product.product"].create({"name": "Cable"})
        wizard = (
            self.env["fsm.add_material"]
            .with_context(active_id=task.id)
            .create(
                {
                    "line_ids": [
                        (
                            0,
                            0,
                            {"product_id": product.id, "product_uom_id": product.uom_id.id, "product_qty": 1},
                        )
                    ],
                }
            )
        )
        wizard.button_accept()
        self.assertEqual(self.env["stock.move"].search([("product_id", "=", product.id)]).state, "done")
