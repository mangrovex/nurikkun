import logging

from odoo import api
from odoo.exceptions import AccessDenied

_logger = logging.getLogger(__name__)


class InvoiceImpl:
    def consulta_factura(self, headers, params, env: api.Environment):
        if env := self.auth(env, headers.get("Usuario"), headers.get("Clave")):
            try:
                code, vat = self.get_params_consultar(params)
                if code == 0:
                    response_data = []
                    client_id = env["res.partner"].search([("vat", "=", vat)])
                    if client_id:
                        invoice_ids = self._open_invoices(env, client_id)
                        if invoice_ids:
                            for invoice in invoice_ids:
                                amount = round(invoice.amount_residual, 2)
                                period = self.get_period(invoice)
                                response_data.append(
                                    {
                                        "CODIGO": 0,
                                        "MONTO": amount,
                                        "FACTURA": invoice.name,
                                        "PERIODO": period,
                                        "NOMBRE": invoice.partner_id.name,
                                        "VENCIMIENTO": invoice.invoice_date_due.strftime("%d/%m/%Y"),
                                        "IDDEUDOR": invoice.partner_id.vat,
                                    }
                                )
                        else:
                            response_data = {
                                "CODIGO": 3,
                                "MONTO": 0.00,
                                "FACTURA": "",
                                "PERIODO": "",
                                "NOMBRE": "",
                                "VENCIMIENTO": "",
                                "IDDEUDOR": vat,
                            }
                    else:
                        response_data = {
                            "CODIGO": 2,
                            "MONTO": 0.00,
                            "FACTURA": "",
                            "PERIODO": "",
                            "NOMBRE": "",
                            "VENCIMIENTO": "",
                            "IDDEUDOR": vat,
                        }
                else:
                    response_data = {
                        "CODIGO": code,
                        "MONTO": 0.00,
                        "FACTURA": "",
                        "PERIODO": "",
                        "NOMBRE": "",
                        "VENCIMIENTO": "",
                        "IDDEUDOR": vat,
                    }
            except Exception:
                response_data = {
                    "CODIGO": 3,
                    "MONTO": 0.00,
                    "FACTURA": "",
                    "PERIODO": "",
                    "NOMBRE": "",
                    "VENCIMIENTO": "",
                    "IDDEUDOR": "",
                }
                return response_data
        else:
            response_data = {
                "CODIGO": 4,
                "MONTO": 0,
                "FACTURA": "",
                "PERIODO": "",
                "NOMBRE": "",
                "VENCIMIENTO": "",
                "IDDEUDOR": "",
            }
        return response_data

    def consulta_nombre(self, headers, params, env: api.Environment):
        response_data = ""
        if env := self.auth(env, headers.get("Usuario"), headers.get("Clave")):
            try:
                code = 0
                client = params.get("Cliente")
                if not isinstance(client, int) or len(str(client)) > 3:
                    code = 5
                # IdDeudor	Identificador del Deudor.	30	String
                vat = params.get("IdDeudor")
                if not isinstance(vat, str) or not vat or len(vat) > 30:
                    code = 5
                # Factura	Identificador de la factura que se desea consultar.	20	String
                invoice = params.get("Factura")
                invoice = invoice.zfill(20) if isinstance(invoice, str) and invoice.isdigit() else invoice
                if not isinstance(invoice, str) or len(invoice) > 20:
                    code = 5
                if code == 0:
                    client_id = env["res.partner"].search([("vat", "=", vat)])
                    invoice_ids = env["account.move"].search(
                        [
                            ("partner_id", "=", client_id.id),
                            ("company_id", "=", env.company.id),
                            ("move_type", "=", "out_invoice"),
                            ("name", "=", invoice),
                        ]
                    )
                    if len(invoice_ids) == 1:
                        response_data = client_id.name
            except Exception:
                response_data = ""
                return response_data
        else:
            response_data = "4"
        return response_data

    def consulta_rubros(self, headers, params, env: api.Environment):
        response_data = []
        if env := self.auth(env, headers.get("Usuario"), headers.get("Clave")):
            try:
                code, invoice, vat = self.get_params_rubros(params)
                if code == 0:
                    client_id = env["res.partner"].search([("vat", "=", vat)])
                    invoice_id = env["account.move"].search(
                        [
                            ("partner_id", "=", client_id.id),
                            ("company_id", "=", env.company.id),
                            ("move_type", "=", "out_invoice"),
                            ("name", "=", invoice),
                        ]
                    )
                    if invoice_id:
                        amount = round(invoice_id.amount_residual, 2)
                        response_data.append({"CODIGO": 0, "CODIGORUBRO": 1, "VALOR": amount})
                    else:
                        response_data = {"CODIGO": 3, "CODIGORUBRO": 1, "VALOR": "0"}
                else:
                    response_data = {"CODIGO": code, "CODIGORUBRO": 1, "VALOR": "0"}
            except Exception as e:
                response_data = {"CODIGO": 1, "CODIGORUBRO": 1, "VALOR": "0"}
                _logger.info("Error del sistema al ejecutar el proceso {}".format(e))
                return response_data
        else:
            response_data = {"CODIGO": 4, "CODIGORUBRO": 1, "VALOR": "0"}
        return response_data

    def pagar(self, headers, params, env: api.Environment):
        response_data = 1
        if env := self.auth(env, headers.get("Usuario"), headers.get("Clave")):
            try:
                amount, bank, branch, invoice, note, response_data, vat = self.get_params_pagar(
                    params, response_data
                )
                if response_data != 5:
                    client_id = env["res.partner"].search([("vat", "=", vat)])
                    invoice_id = env["account.move"].search(
                        [
                            ("partner_id", "=", client_id.id),
                            ("company_id", "=", env.company.id),
                            ("move_type", "=", "out_invoice"),
                            ("name", "=", invoice),
                        ]
                    )
                    invoice_id.lock_for_update()
                    oldest = self._open_invoices(env, client_id)[:1]
                    if not invoice_id or not oldest:
                        return 3
                    if invoice_id != oldest:
                        return 7
                    if amount != round(invoice_id.amount_residual, 2):
                        return 8
                    journal = env["account.journal"].search(
                        [("company_id", "=", env.company.id), ("code", "=", "GTI")], limit=1
                    )
                    if not journal:
                        return 1
                    with env.cr.savepoint():
                        wizard = (
                            env["account.payment.register"]
                            .with_context(
                                active_model="account.move",
                                active_ids=invoice_id.ids,
                            )
                            .create(
                                {
                                    "journal_id": journal.id,
                                    "amount": amount,
                                    "communication": f"{bank} {branch} {note}",
                                }
                            )
                        )
                        wizard._create_payments()
                    return 0
                else:
                    response_data = 5
                    _logger.info("Error datos de entrada")
                    return response_data
            except Exception as e:
                response_data = 1
                _logger.info("Error del sistema al ejecutar el proceso {}".format(e))
                return response_data
        else:
            response_data = 4
        return response_data

    def reversar(self, headers, params, env: api.Environment):
        response_data = 1
        if env := self.auth(env, headers.get("Usuario"), headers.get("Clave")):
            try:
                bank, branch, invoice, response_data, vat = self.get_params_reversar(params, response_data)
                if response_data != 5:
                    client_id = env["res.partner"].search([("vat", "=", vat)])
                    invoice_id = env["account.move"].search(
                        [
                            ("partner_id", "=", client_id.id),
                            ("company_id", "=", env.company.id),
                            ("move_type", "=", "out_invoice"),
                            ("name", "=", invoice),
                        ]
                    )
                    if invoice_id:
                        payments = invoice_id._get_reconciled_payments().filtered(
                            lambda payment: (
                                payment.journal_id.code == "GTI"
                                and (payment.memo or "").startswith(f"{bank} {branch} ")
                            )
                        )
                        if len(payments) == 1 and payments.reconciled_invoice_ids == invoice_id:
                            with env.cr.savepoint():
                                payments.action_draft()
                                payments.action_cancel()
                            response_data = 0
            except Exception:
                response_data = 1
                return response_data
        else:
            response_data = 4
        return response_data

    def auth(self, env, login, password):
        if not login or not password:
            return False
        try:
            info = env["res.users"].authenticate(
                {"type": "password", "login": login, "password": password}, {"interactive": False}
            )
            user_env = env(user=info["uid"], su=False, context={})
            if user_env.user._mfa_type() or not user_env.user.has_group("l10n_cr_gti_collection.group_gti_api_user"):
                return False
            return user_env
        except AccessDenied:
            return False

    def _open_invoices(self, env, partner):
        domain = [
            ("partner_id", "=", partner.id),
            ("state", "=", "posted"),
            ("company_id", "=", env.company.id),
            ("move_type", "=", "out_invoice"),
            ("currency_id.name", "=", "CRC"),
            ("payment_state", "=", "not_paid"),
        ]
        if "state_tributacion" in env["account.move"]._fields:
            domain.append(("state_tributacion", "=", "aceptado"))
        elif not env["ir.config_parameter"].sudo().get_bool(f"l10n_cr_gti_collection.accept_posted_{env.company.id}"):
            # Never silently drop the fiscal acceptance requirement during an upgrade.
            return env["account.move"]
        return env["account.move"].search(domain, order="date, id")

    def get_params_pagar(self, params, response_data):
        client = params.get("Cliente")
        if not isinstance(client, int) or len(str(client)) > 3:
            response_data = 5
        # Contrato	Código del contrato asignado por el banco.	3	Int
        contract = params.get("Contrato")
        if not isinstance(contract, int) or len(str(contract)) > 3:
            response_data = 5
        # IdDeudor	Identificador del Deudor	30	String
        vat = params.get("IdDeudor")
        if not isinstance(vat, str) or not vat or len(vat) > 30:
            response_data = 5
        # Factura	Identificador de la factura que se desea pagar	20	String
        invoice = params.get("Factura")
        invoice = invoice.zfill(20) if isinstance(invoice, str) and invoice.isdigit() else invoice
        if not isinstance(invoice, str) or len(invoice) > 20:
            response_data = 5
        # Periodo	de la factura que se desea pagar.	8	String
        period = params.get("Periodo")
        if not isinstance(period, str) or len(period) > 8:
            response_data = 5
        # Monto	Es el monto total de las facturas a pagar.	18	Decimal (16, 2)
        amount = params.get("Monto")
        if type(amount) not in (int, float) or amount <= 0 or len(str(amount)) > 19:
            response_data = 5
        # Banco	Código de banco donde se realizó el pago.	5	String
        bank = params.get("Banco")
        if not isinstance(bank, str) or len(bank) > 5:
            response_data = 5
        # Agencia	del banco donde se realizó el pago.	6	String
        branch = params.get("Agencia")
        if not isinstance(branch, str) or len(branch) > 6:
            response_data = 5
        # NotaCredito	Es la nota de crédito 	20	Decimal (18, 2)
        note = params.get("NotaCredito")
        if type(note) not in (int, float) or len(str(note)) > 21:
            response_data = 5
        return amount, bank, branch, invoice, note, response_data, vat

    def get_params_reversar(self, params, response_data):
        client = params.get("Cliente")
        if not isinstance(client, int) or len(str(client)) > 3:
            response_data = 5
        # Contrato	Código del contrato asignado por el banco.	3	Int
        contract = params.get("Contrato")
        if not isinstance(contract, int) or len(str(contract)) > 3:
            response_data = 5
        # IdDeudor	Identificador del Deudor	30	String
        vat = params.get("IdDeudor")
        if not isinstance(vat, str) or not vat or len(vat) > 30:
            response_data = 5
        # Factura	Identificador de la factura que se desea pagar	20	String
        invoice = params.get("Factura")
        invoice = invoice.zfill(20) if isinstance(invoice, str) and invoice.isdigit() else invoice
        if not isinstance(invoice, str) or len(invoice) > 20:
            response_data = 5
        # Periodo	de la factura que se desea pagar.	8	String
        period = params.get("Periodo")
        if not isinstance(period, str) or len(period) > 8:
            response_data = 5
        # Banco	Código de banco donde se realizó el pago.	5	String
        bank = params.get("Banco")
        if not isinstance(bank, str) or len(bank) > 5:
            response_data = 5
        # Agencia	del banco donde se realizó el pago.	6	String
        branch = params.get("Agencia")
        if not isinstance(branch, str) or len(branch) > 6:
            response_data = 5
        return bank, branch, invoice, response_data, vat

    def get_period(self, invoice):
        if getattr(invoice, "mensualidad", False) not in [
            "1",
            "2",
            "3",
            "4",
            "5",
            "6",
            "7",
            "8",
            "9",
            "10",
            "11",
            "12",
        ]:
            month = invoice.invoice_date.month
            period = "00%s%s" % (invoice.invoice_date.year, str(month).zfill(2))
        else:
            period = "00%s%s" % (invoice.invoice_date.year, invoice.mensualidad.zfill(2))
        return period

    def get_params_rubros(self, params):
        code = 0
        # Cliente	Código de cliente asignado por el banco.	3	Int
        client = params.get("Cliente")
        if not isinstance(client, int) or len(str(client)) > 3:
            code = 5
        # Contrato	Código del contrato asignado por el banco.	3	Int
        contract = params.get("Contrato")
        if not isinstance(contract, int) or len(str(contract)) > 3:
            code = 5
        # IdDeudor	Identificador del deudor.	30	String
        vat = params.get("IdDeudor")
        if not isinstance(vat, str) or not vat or len(vat) > 30:
            code = 5
        # Factura	Identificador de la factura que se desea consultar.	20	String
        invoice = params.get("Factura")
        invoice = invoice.zfill(20) if isinstance(invoice, str) and invoice.isdigit() else invoice
        if not isinstance(invoice, str) or len(invoice) > 20:
            code = 5
        # Periodo	de la factura que se desea consultar.	8	String
        period = params.get("Periodo")
        if not isinstance(period, str) or len(period) > 8:
            code = 5
        return code, invoice, vat

    def get_params_consultar(self, params):
        code = 0
        # Cliente	Código de cliente asignado por el banco.	3	Int
        client = params.get("Cliente")
        if not isinstance(client, int) or len(str(client)) > 3:
            code = 5
        # Contrato	Código del contrato asignado por el banco.	3	Int
        contract = params.get("Contrato")
        if not isinstance(contract, int) or len(str(contract)) > 3:
            code = 5
        # IdDeudor	Identificador del Deudor.	30	String
        vat = params.get("IdDeudor")
        if not isinstance(vat, str) or not vat or len(vat) > 30:
            code = 5
        # TipoBusqueda	Tipo de búsqueda del deudor, 0 por cedula, 1 por servicio.	1	String
        type_search = params.get("TipoBusqueda")
        if not isinstance(type_search, str) or len(type_search) > 1:
            code = 5
        else:
            if type_search not in ["0", "1"]:
                code = 5
        return code, vat
