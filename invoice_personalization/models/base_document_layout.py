
from odoo import api, fields, models


class BaseDocumentLayout(models.TransientModel):
    _inherit = "base.document.layout"

    mw_header_img = fields.Binary(
        related="company_id.mw_header_img",
        readonly=False,
        help="Replaces whole header with image",
    )
    mw_footer_img = fields.Binary(
        related="company_id.mw_footer_img",
        readonly=False,
        help="Replaces whole footer, disables footer logo",
    )

    @api.depends(
        "mw_footer_img",
        "mw_header_img",
    )
    def _compute_preview(self):
        return super()._compute_preview()
