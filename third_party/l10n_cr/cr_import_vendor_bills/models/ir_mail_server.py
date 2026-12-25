import email
import email.policy
import io
import logging
import zipfile
from pathlib import PurePath

from lxml import etree

from odoo import fields, models
from odoo.exceptions import UserError
from odoo.tools import BinaryBytes

from odoo.addons.cr_electronic_invoice.models.api_facturae import load_xml_data

_logger = logging.getLogger(__name__)


class FetchmailServer(models.Model):
    _inherit = 'fetchmail.server'

    def _fetch_mail(self, batch_limit=50):
        companies = self.env['res.company'].search([
            ('import_bill_automatic', '=', True),
            ('import_bill_mail_server_id', 'in', self.ids),
        ])
        dedicated = companies.import_bill_mail_server_id
        others = self - dedicated
        error = super(FetchmailServer, others)._fetch_mail(batch_limit) if others else None
        for server in dedicated:
            owners = companies.filtered(lambda c: c.import_bill_mail_server_id == server)
            if len(owners) != 1 or server._get_connection_type() != 'imap':
                raise UserError(self.env._('Configure un buzón IMAP exclusivo para cada compañía.'))
            if not server.try_lock_for_update(allow_referencing=True):
                continue
            try:
                server.with_company(owners)._fetch_cr_bills(owners, batch_limit)
            except Exception as exc:
                _logger.exception('No se pudo consultar el buzón de facturas %s', server.id)
                error = exc
        return error

    def _fetch_cr_bills(self, company, limit):
        connection = self._connect__()
        try:
            status, _data = connection.select(mailbox=company.import_bill_folder_import or 'INBOX')
            if status != 'OK':
                raise UserError(self.env._('No se pudo abrir la carpeta de facturas.'))
            status, data = connection.search(None, '(UNSEEN)')
            if status != 'OK':
                raise UserError(self.env._('No se pudieron consultar los mensajes pendientes.'))
            for num in data[0].split()[:limit]:
                status, parts = connection.fetch(num, '(BODY.PEEK[])')
                if status != 'OK':
                    continue
                message = email.message_from_bytes(parts[0][1], policy=email.policy.SMTP)
                with self.env.cr.savepoint():
                    parsed = self.env['mail.thread'].message_parse(message, save_original=False)
                    self._import_cr_message(parsed, company)
                self.env['ir.cron']._commit_progress(1)
                connection.handled_message(num)
            self.date = fields.Datetime.now()
        finally:
            connection.disconnect()

    def _import_cr_message(self, message, company):
        files = []
        for item in message.get('attachments') or ():
            name = item.fname or ''
            content = item.content if isinstance(item.content, bytes) else item.content.encode()
            if name.lower().endswith('.zip'):
                with zipfile.ZipFile(io.BytesIO(content)) as archive:
                    if sum(f.file_size for f in archive.infolist()) > 25 * 1024 * 1024:
                        raise UserError(self.env._('El ZIP descomprimido supera los 25 MiB.'))
                    files.extend((PurePath(f.filename).name, archive.read(f)) for f in archive.infolist()
                                 if f.filename.lower().endswith(('.pdf', '.xml')))
            elif name.lower().endswith(('.pdf', '.xml')):
                files.append((name, content))

        documents = []
        for name, content in files:
            if not name.lower().endswith('.xml'):
                continue
            root = etree.fromstring(content, parser=etree.XMLParser(resolve_entities=False, no_network=True))
            kind = etree.QName(root).localname
            key = root.findtext('{*}Clave')
            if key and kind in ('FacturaElectronica', 'NotaCreditoElectronica', 'NotaDebitoElectronica',
                               'MensajeHacienda'):
                documents.append((kind, key, name, content))

        # Process the invoice before any acknowledgement in the same message.
        for kind, key, name, content in sorted(documents, key=lambda doc: doc[0] == 'MensajeHacienda'):
            moves = self.env['account.move'].with_company(company)
            existing = moves.search([
                ('company_id', '=', company.id), ('number_electronic', '=', key),
                ('move_type', 'in', ('in_invoice', 'in_refund')),
            ], limit=1)
            if kind == 'MensajeHacienda':
                if existing:
                    existing.message_post(attachments=[(name, content)])
                continue
            if existing:
                continue
            journal = company.import_bill_journal_id
            if journal.company_id != company or journal.type != 'purchase':
                raise UserError(self.env._('Seleccione un diario de compras de la compañía.'))
            invoice = moves.create({
                'move_type': 'in_refund' if kind == 'NotaCreditoElectronica' else 'in_invoice',
                'journal_id': journal.id,
                'fname_xml_supplier_approval': name,
                'xml_supplier_approval': BinaryBytes(content),
            })
            load_xml_data(invoice, True, company.import_bill_account_id,
                          company.import_bill_product_id, company.import_bill_account_analytic_id)
            invoice.message_post(attachments=[(name, content)] + [
                (filename, payload) for filename, payload in files if filename.lower().endswith('.pdf')
            ])
