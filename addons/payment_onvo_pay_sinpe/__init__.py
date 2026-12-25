from . import models


def uninstall_hook(env):
    # The ORM also copies methods when a provider is duplicated.
    env["payment.method"].search(
        [
            ("provider_id.code", "=", "onvopaycard"),
            ("code", "=", "onvo_sinpe"),
        ]
    ).active = False
