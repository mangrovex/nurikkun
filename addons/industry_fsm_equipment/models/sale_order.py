from datetime import timedelta

from odoo import fields, models
from odoo.exceptions import UserError


class Subscription(models.Model):
    _inherit = "sale.order"

    subscription_device_ids = fields.One2many("fsm.equipment", "subscription_id", string="Dispositivos")
    fsm_task_id = fields.Many2one("project.task", copy=False, string="Tarea de instalación")

    def _create_installation_task(self):
        self.ensure_one()
        self.lock_for_update()
        if self.fsm_task_id:
            return self.fsm_task_id
        project = self.env["project.project"].search(
            [("is_fsm_isp", "=", True), ("company_id", "=", self.company_id.id)], limit=1
        )
        if not project:
            raise UserError(self.env._("Configure an ISP installation project for this company."))
        self.fsm_task_id = self.env["project.task"].create(
            {
                "name": self.env._("Instalación de %s", self.partner_id.name),
                "partner_id": self.partner_id.id,
                "project_id": project.id,
                "isp_subscription_id": self.id,
                "date_deadline": fields.Datetime.now() + timedelta(days=2),
                "subscription_service_address": self.partner_id.contact_address,
            }
        )
        return self.fsm_task_id
