from unittest.mock import patch

from odoo.tests.common import TransactionCase

from ..tools import sms_api


class TestSms(TransactionCase):
    def test_batch(self):
        account = self.env["iap.account"].get("sms")
        account.provider = "sms_sngcr"
        messages = self.env["sms.sms"].create(
            [{"number": number, "body": "Test"} for number in ("111", "222")]
        )
        with patch.object(sms_api.requests, "post") as post:
            post.return_value.json.return_value = {"success": True}
            messages.send(unlink_sent=False, raise_exception=True)
            self.assertEqual(post.call_count, 2)
            self.assertEqual(messages.mapped("state"), ["sent", "sent"])
