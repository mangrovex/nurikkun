from odoo import models, _
from odoo.exceptions import ValidationError


class ContractLine(models.Model):
    _inherit = 'contract.line'
    _description = 'Description'

    def stop(self, date_end, manual_renew_needed=False, post_message=True):
        if not all(self.mapped("is_stop_allowed")):
            raise ValidationError(_("Stop not allowed for this line"))
        for rec in self:
            if date_end < rec.date_start:
                rec.cancel()
            else:
                rec.write(
                    {
                        "is_auto_renew": False,
                        "manual_renew_needed": manual_renew_needed,
                    }
                )
        return True
