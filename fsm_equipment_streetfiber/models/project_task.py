import logging

from odoo import fields, models, api

_logger = logging.getLogger(__name__)


class ProjectTask(models.Model):
    _inherit = "project.task"

    contract_id = fields.Many2one(
        comodel_name="contract.contract",
        domain="[('partner_id','=',partner_id)]",
        string='Contratos'
    )
    plan = fields.Many2one(
        comodel_name='product.template',
        string='Plan',
        readonly=True,
        store=True,
        required=False)
    new_plan = fields.Many2one(
        comodel_name='product.template',
        string='Nuevo plan',
        readonly=False,
        required=False)
    is_downgrade = fields.Boolean(
        string='Plan degradado'
    )
    location_id = fields.Many2one(
        comodel_name='stock.location',
        string='Bodega retorno')
    is_damaged = fields.Boolean(
        string='Está dañado'
    )
    deactivation_date = fields.Date('Fecha de desvinculación')
    trapemn_mac = fields.Char(
        string='Equipo macs',
        required=False)
    task_type = fields.Selection(
        string='Tipo Servicio',
        selection=[('other', 'Otro'),
                   ('work_order', 'Instalación'),
                   ('change_plan', 'Cambio de Plan'),
                   ('dual_service_retirement', 'Retiro Servicio Dual'),
                   ('complete_withdrawal', 'Retiro Completo'),
                   ('increase_tvbox', 'Incremento TVBox'),
                   ('elimination_tvbox', 'Retiro TVBox'),
                   ('damage_tvbox', 'TVBox reportada dañada'),
                   ('damage_router', 'Router reportado dañado'),
                   ('change_router', 'Cambio de Router'),
                   ('transfer', 'Traslado'),
                   ('internal_transfer', 'Traslado Interno'),
                   ('change_contractor', 'Cambio de circular de contrato'), ],
        default='other',
        required=True, )
    work_crew = fields.Selection(
        string='Cuadrilla',
        selection=[('work_crew_1', 'Cuadrilla 1'),
                   ('work_crew_2', 'Cuadrilla 2'),
                   ('work_crew_3', 'Cuadrilla 3'),
                   ('work_crew_4', 'Cuadrilla 4'), ],
        required=False)
    work_order = fields.Many2one(
        comodel_name='wp.installation.order',
        string='Orden de instalación',
        required=False)
    data = fields.Char(
        string='Data',
        required=False)
    trapemn_product_ids = fields.One2many(
        related='contract_id.trapemn_product_ids',
        string='TV Boxs',
        readonly=False,
        required=False)
    trapemn_message = fields.Char(
        related='contract_id.trapemn_message',
        string='Trapemn message',
        required=False)
    wispro_message = fields.Char(
        string='Respuesta API Wispro',
        required=False)
    is_change_complete = fields.Boolean(
        string='Cambio de plan realizado',
        required=False)

    def action_fsm_validate(self, stop_running_timers=False):
        res = super(ProjectTask, self).action_fsm_validate()
        for trapemn in self.trapemn_product_ids:
            if trapemn.state == 'damaged':
                trapemn.create_internal_transfer(trapemn.product_id.name, 'Clientes', self.get_work_crew_label(),
                                                 'Equipo dañado')
                trapemn.trapemn_unlink_macs()
                if self.work_crew:
                    trapemn.unlink()
            elif trapemn.state == 'to_withdraw' and trapemn.deactivation_date == fields.Date.today():
                trapemn.create_internal_transfer(trapemn.product_id.name, 'Clientes', self.get_work_crew_label(),
                                                 'Retiro equipo')
                trapemn.trapemn_unlink_macs()
                if self.work_crew:
                    trapemn.unlink()

    @api.onchange('contract_id')
    def onchange_contract_ids(self):
        for record in self:
            if record.contract_id:
                record.plan = self.env['product.template'].search([('wp_id', '=', record.contract_id.wp_plan_id)],
                                                                  limit=1)
                record.data = record.contract_id.wp_address_additional_data

    def wispro_change_plan(self):
        if self.contract_id and self.new_plan:
            connector = self.env['wispro.connector'].search([('active', '=', True)])
            contract_id = self.contract_id.wp_id
            params = {
                'plan_id': self.new_plan.wp_id,
                'wp_address_additional_data': self.data
            }
            result = connector.put_contract(contract_id=contract_id, params=params)
            status = result['status']
            if status != 200:
                self.wispro_message = result['message']
            else:
                self.wispro_message = 'Cambio exitoso'

    @api.model
    def get_work_crew_label(self):
        # Obtiene el valor del campo
        field_value = self.work_crew
        # Obtiene las opciones del campo selección
        field_selection = dict(self._fields['work_crew'].selection)
        # Retorna el nombre de la opción
        return field_selection.get(field_value, 'Unknown')

    def trapemn_disabled_client(self):
        if len(self.contract_id) == 1:
            self.contract_id.trapemn_disabled_client()

    def trapemn_enabled_client(self):
        if len(self.contract_id) == 1:
            self.contract_id.trapemn_enabled_client()

    def trapemn_delete_client(self):
        if len(self.contract_id) == 1:
            self.contract_id.trapemn_delete_client()

    def trapemn_create_client(self):
        if len(self.contract_id) == 1:
            self.contract_id.trapemn_create_client()

    def trapemn_create_macs(self):
        for line in self.trapemn_product_ids:
            line.trapemn_create_macs()

    def trapemn_damaged_macs(self):
        for line in self.trapemn_product_ids:
            if line.state == 'created':
                line.state = 'damaged'

    def trapemn_draw_back_macs(self):
        for line in self.trapemn_product_ids:
            if line.state == 'created':
                line.state = 'to_withdraw'

    def cron_to_withdraw_tvbox(self):
        task_ids = self.env['project.task'].search([('fsm_done', '=', True)])
        for task_id in task_ids:
            for trapemn in task_id.trapemn_product_ids:
                if trapemn.state == 'to_withdraw' and trapemn.deactivation_date == fields.Date.today():
                    _logger.info('Retiro Task: %s TVBox: %s ' % (task_id.name, task_id))
                    trapemn.create_internal_transfer(trapemn.product_id.name, 'Clientes', task_id.get_work_crew_label(),
                                                     'Retiro equipo')
                    trapemn.trapemn_unlink_macs()
                    # trapemn.unlink()

    def cron_change_plan(self):
        task_ids = self.env['project.task'].search([('fsm_done', '=', True)])
        for task_id in task_ids:
            if task_id.contract_id and task_id.new_plan and task_id.is_downgrade and not task_id.is_change_complete:
                connector = self.env['wispro.connector'].search([('active', '=', True)])
                contract_id = task_id.contract_id.wp_id
                params = {
                    'plan_id': task_id.new_plan.wp_id,
                    'wp_address_additional_data': self.data
                }
                result = connector.put_contract(contract_id=contract_id, params=params)
                status = result['status']
                if status == 200:
                    task_id.wispro_message = 'Cambio exitoso'
                    task_id.is_change_complete = True
                else:
                    task_id.wispro_message = 'Error API wispro'
