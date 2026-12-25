from odoo import models
from odoo.addons.account.models.chart_template import template


class AccountChartTemplate(models.AbstractModel):
    _inherit = 'account.chart.template'

    @template('cr', 'account.tax.group')
    def _get_fe_cr_tax_groups(self):
        return self._parse_csv('cr', 'account.tax.group', module='cr_electronic_invoice')

    @template('cr', 'account.tax')
    def _get_fe_cr_taxes(self):
        return self._parse_csv('cr', 'account.tax', module='cr_electronic_invoice')
