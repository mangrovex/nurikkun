from unittest.mock import patch

from odoo.tests.common import TransactionCase

from ..models import connection


class TestTrapemn(TransactionCase):
    def test_client(self):
        client = connection.ConnectionTrapemn("https://example.invalid", "test")
        with patch.object(connection.requests, "post") as post:
            post.return_value.status_code = 200
            post.return_value.json.return_value = {"clients": []}
            self.assertEqual(client.post_get_clients({})["clients"], [])
            self.assertTrue(post.call_args.kwargs["verify"])
