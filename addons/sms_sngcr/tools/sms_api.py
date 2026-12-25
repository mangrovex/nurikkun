import requests
from odoo.addons.sms.tools.sms_api import SmsApi


class SmsSngcrApi(SmsApi):
    SNGCR_ENDPOINT = "https://sms.sngcr.app/services/send.php"

    def _prepare_sngcr_params(self, account, number, message):
        # * @param string     $number      The mobile number where you want to send message.
        #  * @param string     $message     The message you want to send.
        #  * @param int|string $device      The ID of a device you want to use to send this message.
        #  * @param int        $schedule    Set it to timestamp when you want to send this message.
        #  * @param bool       $isMMS       Set it to true if you want to send MMS message instead of SMS.
        #  * @param string     $attachments Comma separated list of image links you want to attach to the message. Only works for MMS messages.
        #  * @param bool       $prioritize  Set it to true if you want to prioritize this message.
        return {
            "number": number,
            "message": message,
            "key": account.sudo().sms_sngcr_key,
            "devices": account.sms_sngcr_device_id,
            "type": "sms",
            "prioritize": 0,
        }

    def _send_sms_batch(self, messages, delivery_reports_url=False):
        results = []
        for message in messages:
            for recipient in message["numbers"]:
                uuid = recipient["uuid"]
                try:
                    response = requests.post(
                        self.SNGCR_ENDPOINT,
                        data=self._prepare_sngcr_params(
                            self.account, recipient["number"], message["content"]
                        ),
                        timeout=20,
                    )
                    response.raise_for_status()
                    payload = response.json()
                    error = False if payload.get("success") else payload.get("error") or "SNGCR"
                except (requests.RequestException, ValueError):
                    error = "SNGCR"
                if error:
                    self.env["sms.sms"].search([("uuid", "=", uuid)]).error_detail = str(error)
                results.append({"uuid": uuid, "state": "server_error" if error else "delivered"})
        return results
