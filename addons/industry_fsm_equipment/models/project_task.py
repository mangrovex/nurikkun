import logging

from odoo import fields, models
from odoo.exceptions import UserError

_logger = logging.getLogger(__name__)


class ProjectTask(models.Model):
    _inherit = "project.task"

    subscription_service_address = fields.Char(string="Dirección de instalación")
    subscription_device_id = fields.Many2one(
        comodel_name="fsm.equipment",
        domain="[('subscription_id','=', isp_subscription_id)]",
        string="Dispositivo instalado",
    )
    task_checklist_ok = fields.Boolean(string="Checklist completado")
    equipment_delivery_picking_id = fields.Many2one("stock.picking", string="Entrega del dispositivo")

    isp_subscription_id = fields.Many2one(
        "sale.order", string="ISP subscription", check_company=True, copy=False
    )

    def _isp_warehouse(self):
        self.ensure_one()
        return (self.isp_subscription_id or self.sale_order_id).warehouse_id or self.env.user.with_company(
            self.company_id or self.env.company
        )._get_default_warehouse_id()

    def _create_isp_delivery(self, moves):
        warehouse = self._isp_warehouse()
        if not warehouse or not self.partner_id:
            raise UserError(self.env._("A warehouse and customer are required."))
        return self.env["stock.picking"].create(
            {
                "partner_id": self.partner_id.id,
                "company_id": warehouse.company_id.id,
                "picking_type_id": warehouse.out_type_id.id,
                "location_id": warehouse.lot_stock_id.id,
                "location_dest_id": self.partner_id.with_company(
                    warehouse.company_id
                ).property_stock_customer.id,
                "origin": self.name,
                "move_ids": [fields.Command.create(move) for move in moves],
            }
        )

    def action_create_device_delivery(self):
        self.ensure_one()
        self.lock_for_update()
        device = self.subscription_device_id
        if (
            not device.product_id
            or not self.isp_subscription_id
            or device.subscription_id != self.isp_subscription_id
        ):
            raise UserError(self.env._("Select a device with a product for this subscription."))
        if self.equipment_delivery_picking_id and self.equipment_delivery_picking_id.state != "cancel":
            raise UserError(self.env._("This task already has a delivery."))
        picking = self._create_isp_delivery(
            [
                {
                    "product_id": device.product_id.id,
                    "product_uom_qty": 1,
                    "uom_id": device.product_id.uom_id.id,
                }
            ]
        )
        device.write({"state": "assigned", "picking_id": picking.id})
        self.equipment_delivery_picking_id = picking
        return True

    def action_activate_device(self):
        self.ensure_one()
        if not self.subscription_device_id:
            raise UserError(self.env._("No hay dispositivo asignado para activar"))
        self.subscription_device_id.action_activate_device()
