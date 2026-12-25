from odoo import fields, models


class AccountJournalInherit(models.Model):
    _name = 'account.journal'
    _description = 'Account Journal Inherit'
    _inherit = 'account.journal'

    # ==============================================================================================
    #                                          INHERIT JOURNALS
    # ==============================================================================================

    sucursal = fields.Integer(
        default="1"
    )
    terminal = fields.Integer(
        default="1"
    )
    FE_sequence_id = fields.Many2one(
        comodel_name="ir.sequence",
        string="Electronic Invoice Sequence"
    )
    TE_sequence_id = fields.Many2one(
        comodel_name="ir.sequence",
        string="Electronic Ticket Sequence"
    )
    FEE_sequence_id = fields.Many2one(
        comodel_name="ir.sequence",
        string="Sequence of Electronic Export Invoices"
    )
    NC_sequence_id = fields.Many2one(
        comodel_name="ir.sequence",
        string="Electronic Credit Notes Sequence"
    )
    ND_sequence_id = fields.Many2one(
        comodel_name="ir.sequence",
        string="Electronic Debit Notes Sequence"
    )
    expense_product_id = fields.Many2one(
        comodel_name='product.product',
        string="Default product for expenses when loading data from XML",
        help="The default product used when loading Costa Rican digital invoice"
    )
    expense_account_id = fields.Many2one(
        comodel_name='account.account',
        string="Default Expense Account when loading data from XML",
        help="The expense account used when loading Costa Rican digital invoice"
    )
    expense_analytic_account_id = fields.Many2one(
        comodel_name='account.analytic.account',
        string="Default Analytic Account for expenses when loading data from XML",
        help="The analytic account used when loading Costa Rican digital invoice"
    )
    load_lines = fields.Boolean(
        string="Indicates if invoice lines should be load when loading a Costa Rican Digital Invoice",
        default=True
    )
