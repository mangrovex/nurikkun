from unittest.mock import patch

from odoo.tests.common import TransactionCase

from ..models import connection


class TestSmartOlt(TransactionCase):
    def test_query(self):
        client = connection.ConnectionSmartoltApi("https://example.invalid", "test")
        with patch.object(connection, "rq") as request:
            request.return_value.status_code = 200
            request.return_value.content = b'{"status":true,"response_code":"success"}'
            self.assertTrue(client.get_onus_statuses({"olt_id": 5})["status"])
            self.assertIn("olt_id=5", request.call_args.kwargs["url"])

    def test_key_not_readable_by_internal_user(self):
        from odoo.exceptions import AccessError
        from odoo.tests.common import new_test_user

        user = new_test_user(self.env, login="ispuser", groups="base.group_user")
        with self.assertRaises(AccessError):
            self.env.company.with_user(user).read(["smartolt_api_key"])
