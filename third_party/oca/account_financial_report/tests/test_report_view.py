# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
import json

from odoo.tests import HttpCase, tagged
from odoo.tools.json import json_default


@tagged("post_install", "-at_install")
class TestFinancialReportView(HttpCase):
    def test_trial_balance_view(self):
        wizard = self.env["trial.balance.report.wizard"].create(
            {
                "date_from": "2025-01-01",
                "date_to": "2025-12-31",
                "fy_start_date": "2025-01-01",
                "show_hierarchy": True,
            }
        )
        action = wizard.button_export_html()
        self.browser_js(
            "/odoo?debug=1",
            """
            (async () => {
                const { action } = odoo.__WOWL_DEBUG__.root.env.services;
                await action.doAction(%s);
                for (const format of ["PDF", "XLSX"]) {
                    if (!document.querySelector('button[aria-label="Export ' + format + '"]')) {
                        throw new Error("Missing export button for " + format);
                    }
                }
                console.log("test successful");
            })();
            """ % json.dumps(action, default=json_default),
            ready="Boolean(odoo.__WOWL_DEBUG__?.root?.env?.services?.action)",
            login="admin",
        )
