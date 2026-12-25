# -*- coding: utf-8 -*-
# Desarrollado por FacturaOdooCR.com

from . import models
from . import controllers


from odoo.addons.payment import setup_provider, reset_payment_provider


def post_init_hook(env):
    setup_provider(env, "onvopaycard")


def uninstall_hook(env):
    reset_payment_provider(env, "onvopaycard")
