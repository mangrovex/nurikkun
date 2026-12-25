from odoo import _, api, fields, models
from odoo.exceptions import UserError


class FsmAddMaterial(models.TransientModel):
    _name = "fsm.add_material"
    _description = "Wizard add material"

    name = fields.Char(
        string="Empty",
    )
    line_ids = fields.One2many(
        comodel_name="fsm.add_material.line",
        inverse_name="wizard_id",
        string="Lines",
    )

    def button_accept(self):
        self.ensure_one()
        task = self.env["project.task"].browse(self.env.context.get("active_id")).exists()
        if not task or not task.partner_id:
            raise UserError(_("Select a task with a customer."))
        task.check_access("write")
        if not self.line_ids or any(line.product_qty <= 0 for line in self.line_ids):
            raise UserError(_("The amounts must be positive."))
        if len(self.line_ids) != len(self.line_ids.product_id):
            raise UserError(_("There are duplicated products in wizard lines!"))
        billable, moves = [], []
        for line in self.line_ids:
            product = line.product_id
            qty = line.product_uom_id._compute_quantity(line.product_qty, product.uom_id)
            values = {"product_id": product.id, "product_uom_qty": qty}
            if line.is_invoiced:
                billable.append(fields.Command.create(values))
            else:
                moves.append({**values, "uom_id": product.uom_id.id})
        pickings = self.env["stock.picking"]
        if billable:
            warehouse = task._isp_warehouse()
            sale = (
                self.env["sale.order"]
                .with_company(warehouse.company_id)
                .create(
                    {
                        "partner_id": task.partner_id.id,
                        "warehouse_id": warehouse.id,
                        "origin": task.name,
                        "order_line": billable,
                    }
                )
            )
            sale.action_confirm()
            pickings |= sale.picking_ids
            task.message_post(body=sale._get_html_link())
        if moves:
            pickings |= task._create_isp_delivery(moves)
        for picking in pickings:
            picking.action_assign()
            for move in picking.move_ids:
                move.quantity = move.product_uom_qty
                move.picked = True
            action = picking.button_validate()
            if isinstance(action, dict) and picking.state != "done":
                raise UserError(_("Complete lots, serials and delivery details before validating."))
            task.message_post(body=picking._get_html_link())
        return {"type": "ir.actions.act_window_close"}


class FsmAddMaterialLine(models.TransientModel):
    _name = "fsm.add_material.line"
    _description = "Wizard lines"

    name = fields.Char(
        string="Empty",
    )
    wizard_id = fields.Many2one(
        comodel_name="fsm.add_material",
        string="Wizard",
        ondelete="cascade",
    )
    product_id = fields.Many2one(
        comodel_name="product.product",
        string="Product",
        domain='[("type", "=", "consu")]',
        required=True,
    )
    quantity_available = fields.Float(
        string="Available quantity",
        readonly=True,
    )
    product_qty = fields.Float(
        string="Applied quantity",
    )
    product_uom_id = fields.Many2one(
        comodel_name="uom.uom",
        string="Unit of measure",
        required=True,
    )
    is_invoiced = fields.Boolean(
        string="Is invoiced",
    )
    move_id = fields.Many2one(
        comodel_name="stock.move",
        string="Stock move",
        readonly=True,
    )

    @api.onchange("product_id")
    def onchange_product_id(self):
        fsm_order = self.env["project.task"].browse(self.env.context.get("active_id", []))
        location_id = fsm_order._isp_warehouse().lot_stock_id.id
        for line in self:
            line.product_uom_id = line.product_id and line.product_id.uom_id.id or False
            line.quantity_available = (
                line.product_id and line.product_id.with_context(location=location_id).qty_available
            )
