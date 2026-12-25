#  Copyright 2023 Tecnativa - Carolina Fernandez
#  License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).

from odoo.exceptions import ValidationError
from odoo.tests import common, tagged


@tagged("post_install", "-at_install")
class TestAccountAgeReportConfiguration(common.TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.account_age_report_config = cls.env[
            "account.age.report.configuration"
        ].create(
            {
                "name": "Intervals configuration",
                "line_ids": [
                    (
                        0,
                        0,
                        {
                            "name": "1-30",
                            "inferior_limit": 30,
                        },
                    ),
                ],
            }
        )

    def test_check_line_ids_constraint(self):
        with self.assertRaises(ValidationError):
            self.env["account.age.report.configuration"].create(
                {"name": "Interval configuration", "line_ids": False}
            )

    def test_check_lower_inferior_limit_constraint(self):
        with self.assertRaises(ValidationError):
            self.account_age_report_config.line_ids.inferior_limit = 0

        with self.assertRaises(ValidationError):
            self.account_age_report_config.line_ids.inferior_limit = -1

    def test_other_company_intervals_are_private(self):
        other = self.env["res.company"].create({"name": "Other interval company"})
        config = self.account_age_report_config
        line = config.line_ids
        config.sudo().company_id = other
        for record in (config, line):
            restricted = record.with_user(self.env.ref("base.user_admin")).with_context(
                allowed_company_ids=[self.env.company.id]
            )
            self.assertFalse(restricted.search([("id", "=", record.id)]))
