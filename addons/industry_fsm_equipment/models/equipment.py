from odoo import _, api, fields, models
from odoo.addons.smartolt_connector.models.connection import ConnectionSmartoltApi
from odoo.exceptions import ValidationError


class Equipment(models.Model):
    _name = "fsm.equipment"
    _description = "Partner-Owned Equipment"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "sequence, id"
    sequence = fields.Integer(default=10)

    name = fields.Char(string="SN")
    code = fields.Char(string="MAC")
    state = fields.Selection(
        selection=[
            ("stock", "En stock"),
            ("installed", "Instalado"),
            ("authorize", "Autorizado"),
            ("assigned", "Asignado"),
            ("retired", "Retirado"),
        ],
        default="stock",
        string="Estado",
    )
    state_onu = fields.Selection(
        selection=[
            ("enable", "Habilitado"),
            ("disable", "Deshabilitado"),
        ],
        default="enable",
        string="Estado ONU",
    )
    state_catv = fields.Selection(
        [("draft", "Sin servicio"), ("enable", "Habilitado"), ("disable", "Deshabilitado")],
        default="draft",
        string="Estado CATV",
    )
    subscription_id = fields.Many2one(comodel_name="sale.order", string="Subscripción")
    picking_id = fields.Many2one(comodel_name="stock.picking", string="Entrega relacionada")
    message = fields.Text()
    tag_ids = fields.Many2many(
        comodel_name="fsm.equipment.tag",
        string="Tags",
    )
    description = fields.Text(tracking=True)
    partner_id = fields.Many2one(
        comodel_name="res.partner",
        string="Physical Address",
        tracking=True,
        ondelete="restrict",
        required=False,
    )
    location_notes = fields.Text(
        string="Physical Location Notes",
        tracking=True,
        help="Any useful information about physical location (door codes, directions, etc.).",
    )
    task_ids = fields.Many2many(
        comodel_name="project.task",
        relation="fsm_task_equipment_rel",
        column1="equipment_id",
        column2="task_id",
        string="Interventions",
    )
    active = fields.Boolean(
        default=True,
        tracking=True,
    )
    parent_id = fields.Many2one(
        "fsm.equipment",
        tracking=True,
    )
    inherited_partner_id = fields.Many2one(
        comodel_name="res.partner",
        string="Main Equipment Location",
        readonly=True,
        compute="_compute_inherited_partner_id",
        recursive=True,
    )
    child_ids = fields.One2many(
        "fsm.equipment",
        inverse_name="parent_id",
        string="Components",
        tracking=True,
    )
    product_id = fields.Many2one(
        "product.product",
        ondelete="restrict",
        help="The product that represents this equipment, if any.",
    )

    @api.depends("parent_id", "parent_id.partner_id", "parent_id.inherited_partner_id")
    def _compute_inherited_partner_id(self):
        for rec in self:
            if not rec.parent_id:
                rec.inherited_partner_id = False
                continue
            rec.inherited_partner_id = rec.parent_id.partner_id or rec.parent_id.inherited_partner_id

    @api.constrains("parent_id", "partner_id")
    def _constrain_only_root_has_partner(self):
        if self._has_cycle("parent_id"):
            raise ValidationError(self.env._("Equipment cannot contain itself."))
        for rec in self:
            if rec.partner_id and rec.parent_id:
                raise ValidationError(_("Only top-level (root) equipments can be linked to a partner."))
            if not rec.parent_id and not rec.partner_id:
                raise ValidationError(_("Top-level (root) equipments must be linked to a partner."))

    _rec_names_search = ["code", "name", "partner_id.name"]

    def action_view_equipment(self):
        return {
            "name": "Equipment",
            "view_mode": "form",
            "res_id": self.id,
            "context": self.env.context,
            "res_model": "fsm.equipment",
            "type": "ir.actions.act_window",
        }

    @api.depends("code", "name")
    def _compute_display_name(self):
        for rec in self:
            tag_part = "[%s] " % rec.code if rec.code else ""
            name = rec.name or ""
            rec.display_name = tag_part + name

    def action_activate_device(self):
        self.ensure_one()
        self.check_access("write")
        order = self.subscription_id
        if not order or not self.name or not order.onu_external_id:
            raise ValidationError(
                self.env._("Select a subscription with an ONU external ID and enter its serial.")
            )
        company = order.company_id
        client = ConnectionSmartoltApi(company.smartolt_url, company.smartolt_api_key)
        details = client.get_onu_details(order.onu_external_id).get("data", {}).get("onu_details", {})
        if details.get("sn") != self.name:
            raise ValidationError(self.env._("The ONU serial does not match SmartOLT."))
        order._set_service_status(True)
        self.write({"state": "authorize", "state_onu": "enable"})
