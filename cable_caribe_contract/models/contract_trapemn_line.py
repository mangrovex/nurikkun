import logging

from odoo import models, fields, api
from odoo.exceptions import UserError

_logger = logging.getLogger(__name__)


class ContractTrapemnLine(models.Model):
    _name = 'contract.trapemn.line'
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _description = 'Trapemn MACS'

    contract_id = fields.Many2one(
        comodel_name="contract.contract",
        string="Contract",
        required=True,
        index=True,
        auto_join=True,
        ondelete="cascade",
    )
    contract_number = fields.Char(
        string="Contrato #",
        related="contract_id.wp_public_id",
        store=True
    )
    partner_id = fields.Many2one(
        comodel_name="res.partner",
        string="Contratante",
        related="contract_id.partner_id"
    )
    location_id = fields.Many2one(
        comodel_name="stock.location",
        domain=[('usage', '!=', 'view'),('installation_crew_location','=',True)],
        string="Cuadrilla")
    product_domain = fields.Char(
        string='Product_domain',
        required=False)
    product_id = fields.Many2one(
        comodel_name="stock.lot",
        string="Producto Serial/MAC")
    deactivation_date = fields.Date('Fecha de desvinculación')
    name = fields.Text(string="Description", compute='_compute_name')
    state = fields.Selection(
        string='Estado',
        selection=[('draft', 'En lista'),
                   ('created', 'Creada'),
                   ('damaged', 'Dañada'),
                   ('to_withdraw', 'Por retirar'),
                   ],
        default='draft',
        required=False, )

    @api.depends('contract_id', 'product_id')
    def _compute_name(self):
        for record in self:
            if record.contract_id:
                record.name = '%s-%s' % (record.contract_id.wp_public_id, record.product_id.product_id.name)

    @api.onchange('product_id')
    def _onchange_product_id(self):
        if self.product_id:
            self.name = '%s-%s' % (self.contract_id.wp_public_id, self.product_id.product_id.name)

    def trapemn_create_macs(self):
        if self.state == 'draft':
            trapemn = self.env['trapemn.connector'].search([('name', '=', 'TRAPEMN')])
            data = {
                "identificador": self.contract_id.wp_public_id,
                "vincular": ["%s" % self.product_id.name]
            }
            result = trapemn.post_desvincular_dispositivo(data)
            if result['status'] == 200:
                self.contract_id.trapemn_message = '%s: %s' % (result['message'], result['messages'])
                stock_lot = self.env['stock.lot'].search([('name', '=', self.product_id.name)])
                internal_transfer = self.create_internal_transfer(self.product_id.name, stock_lot.location_id.name,
                                                                  'Clientes', '').name
                self.state = 'created'
            else:
                self.contract_id.trapemn_message = result['message']

    def trapemn_unlink_macs(self):
        trapemn = self.env['trapemn.connector'].search([('name', '=', 'TRAPEMN')])
        data = {
            "identificador": self.contract_id.wp_public_id,
            "desvincular": ["%s" % self.product_id.name]
        }
        result = trapemn.post_desvincular_dispositivo(data)
        if result['status'] == 200:
            self.contract_id.trapemn_message += result['message']
            self.state='to_withdraw'
        else:
            self.contract_id.trapemn_message += 'error'

    def trapemn_damaged_macs(self):
        if self.state == 'created':
            # self.trapemn_unlink_macs()
            self.state = 'damaged'
            project_project = self.env['project.project'].search([('name', '=', 'Servicio externo')], limit=1)
            vals = {
                'name': 'Equipo reportado como dañado',
                'partner_id': self.contract_id.partner_id.id,
                'trapemn_mac': self.product_id.name,
                'is_damaged': True,
                'project_id': project_project.id
            }
            project_task = self.env['project.task'].create(vals)
            project_task.contract_id = self.contract_id.id
        else:
            raise UserError('Ya está creada la orden de retiro por daño')

    def trapemn_draw_back_macs(self):
        if self.state == 'created':
            if self.deactivation_date:
                project_project = self.env['project.project'].search([('name', '=', 'Servicio externo')], limit=1)
                self.state = 'to_withdraw'
                vals = {
                    'name': 'Equipo a retirar',
                    'partner_id': self.contract_id.partner_id.id,
                    'contract_id': self.contract_id.id,
                    'trapemn_mac': self.product_id.name,
                    'is_damaged': False,
                    'project_id': project_project.id,
                    'deactivation_date': self.deactivation_date,
                }
                project_task = self.env['project.task'].create(vals)
                project_task.contract_id = self.contract_id.id,
                _logger.info('%s' % project_task.name)
            else:
                raise UserError('Ingresar la fecha de desactivación en TRAPEMN')
        else:
            raise UserError('Ya está creada la orden de retiro')

    # Crear un registro de traslado interno
    def create_internal_transfer(self, serial, location_name, location_dest_name, description, is_damaged=None):
        # Definir el almacén y las ubicaciones de origen y destino
        stock_warehouse_id = self.env['stock.warehouse'].search([
            ('code', '=', 'WH'),  # Filtra para obtener el tipo de operación 'interno'
            ('company_id', '=', self.env.user.company_id.id)  # Almacén de la compañía
        ], limit=1)
        picking_type_id = self.env['stock.picking.type'].search([
            ('code', '=', 'internal'),  # Filtra para obtener el tipo de operación 'interno'
            ('warehouse_id', '=', stock_warehouse_id.id)  # Almacén de la compañía
        ], limit=1)
        if not picking_type_id:
            raise ValueError('No se ha encontrado un tipo de operación de transferencia interna.')
        # Crear el picking (traslado)
        location_id = self.env['stock.location'].search([
            ('name', '=', location_name)
        ], limit=1)  # Ubicación de origen
        location_dest_id = self.env['stock.location'].search([
            ('name', '=', location_dest_name)
        ], limit=1)  # Ubicación de destino
        picking = self.env['stock.picking'].create({
            'picking_type_id': picking_type_id.id,
            'location_id': location_id.id,
            'location_dest_id': location_dest_id.id,
            'move_type': 'direct',  # Transferencia directa
            'partner_id': self.contract_id.partner_id.id,
            'origin': self.contract_id.wp_public_id
        })
        # Definir los productos y cantidades
        product = self.env['product.product'].search([('name', '=', self.product_id.product_id.name)], limit=1)
        if not product:
            raise ValueError('Producto no encontrado.')
        # Crear las líneas de movimientos de stock (productos a transferir)
        move = self.env['stock.move'].create({
            'name': product.name,
            'product_id': product.id,
            'product_uom_qty': 1,  # Cantidad a transferir
            'product_uom': product.uom_id.id,
            'location_id': picking.location_id.id,
            'location_dest_id': picking.location_dest_id.id,
            'picking_id': picking.id,
        })
        # Confirmar y realizar el traslado
        picking.action_confirm()  # Confirmar el picking
        picking.move_line_ids.unlink()
        # Buscar o crear el lote/número de serie
        serial_number = serial  # Número de serie que deseas asignar
        lot = self.env['stock.lot'].search([('name', '=', serial_number), ('product_id', '=', product.id)],
                                           limit=1)
        # Crear el stock move line, que incluye el número de serie
        self.env['stock.move.line'].create({
            'move_id': move.id,
            'product_id': product.id,
            'quantity': 1,  # Indica que la operación ya está realizada
            'product_uom_id': product.uom_id.id,
            'location_id': picking.location_id.id,
            'location_dest_id': picking.location_dest_id.id,
            'lot_id': lot.id,  # Asignar el número de serie
        })
        picking.button_validate()  # Validar y completar la transferencia
        lot.write({
            'note': description,
            'is_damaged': is_damaged,
            'contract_wp_id': self.contract_id.wp_public_id
        })
        return picking

    @api.onchange('state')
    def onchange_state(self):
        if self.state == 'to_withdraw':
            if not self.deactivation_date:
                raise UserError('Ingresar la fecha de desactivación en TRAPEMN')

    @api.onchange('location_id')
    def onchange_location(self):
        if self.location_id:
            domain = [('is_damaged', '!=', True),('location_id', '=', self.location_id.id)]
        else:
            domain = [('location_id', '=', 0)]
        self.product_domain = domain
