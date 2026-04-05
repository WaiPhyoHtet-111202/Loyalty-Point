from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError


class LoyaltyMember(models.Model):
    _name = 'loyalty.member'
    _description = 'Loyalty Member'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name_search = ['name', 'phone', 'email', 'nrc']

    name = fields.Char(string='Name', required=True)
    phone = fields.Char(string='Phone', required=True)
    email = fields.Char(string='Email', required=True)
    date_of_birth = fields.Date(string='Date of Birth', default=fields.Date.today())
    age = fields.Integer(string='Age', compute='_compute_age')
    gender = fields.Selection([('male', 'Male'), ('female', 'Female')], string='Gender')
    nrc_type = fields.Selection([('nrc', 'NRC'), ('other', 'Other NRC')], default='nrc')
    state_code_id = fields.Many2one('state.code')
    township_code_id = fields.Many2one('township.code', domain="[('code_id','=',state_code_id)]")
    nrc_type_id = fields.Many2one('nrc.type')
    nrc_number = fields.Char(string='NRC Number')
    other_nrc = fields.Text(string='Other NRC')
    nrc = fields.Char(string='NRC', compute='_compute_nrc')
    street = fields.Text(string='Street 1')
    city = fields.Char(string='City')
    country_id = fields.Many2one('res.country', string='Country')
    state_id = fields.Many2one('res.country.state', string='State')
    total_points = fields.Float(string='Total Points', compute='_compute_points', store=True, digits=(16, 0))
    membership_level = fields.Char('Membership Level', compute="_compute_membership_level", store=True)
    employee_id = fields.Many2one('hr.employee', string='Employee')
    department_id = fields.Many2one('hr.department', string='Department', related='employee_id.department_id')
    reporter_id = fields.Many2one('hr.employee', string='Reporter', related='employee_id.department_id.manager_id')
    member_card_line_ids = fields.One2many('member.card.line', 'member_id')
    point_history_ids = fields.One2many('point.transaction', 'member_id')

    @api.constrains('date_of_birth')
    def _check_date_of_birth(self):
        for rec in self:
            if rec.date_of_birth > fields.Date.today():
                raise UserError(_('The date of birth cannot be greater than today'))

    @api.depends('date_of_birth')
    def _compute_age(self):
        today = fields.Date.today()
        for rec in self:
            if rec.date_of_birth:
                rec.age = today.year - rec.date_of_birth.year
            else:
                rec.age = 0

    @api.constrains('nrc_number', 'state_code_id')
    def _check_nrc_number(self):
        for rec in self:
            if rec.nrc_number and len(rec.nrc_number) != 6:
                raise UserError(_('NRC number must be 6 digits'))
            duplicate_nrc = self.search(
                [('id', '!=', rec.id), ('state_code_id', '=', rec.state_code_id.id),
                 ('nrc_number', '=', rec.nrc_number)])
            if duplicate_nrc:
                raise ValidationError(_("This NRC Number is already in use"))

    @api.onchange('state_code_id')
    def onchange_state_code(self):
        for rec in self:
            rec.township_code_id = False
            rec.nrc_type_id = False
            rec.nrc_number = False

    @api.constrains('phone')
    def _check_phone(self):
        for rec in self:
            if not rec.phone.isdigit() or len(rec.phone) > 11:
                raise UserError(_('Invalid Phone Number'))
            duplicate_phone = self.search([('id', '!=', rec.id), ('phone', '=', rec.phone)])
            if duplicate_phone:
                raise ValidationError(_("This Phone Number is already in use"))

    @api.constrains('email')
    def _check_email(self):
        for rec in self:
            duplicate_email = self.search([('id', '!=', rec.id), ('email', '=', rec.email)])
            if duplicate_email:
                raise ValidationError(_("This Email is already in use"))

    @api.onchange('nrc_type')
    def onchange_method_nrc_type(self):
        for rec in self:
            rec.state_code_id = False
            rec.township_code_id = False
            rec.nrc_type_id = False
            rec.nrc_number = False
            rec.other_nrc = False

    @api.onchange('country_id')
    def onchange_method_country(self):
        for rec in self:
            rec.state_id = False

    @api.depends('state_code_id', 'township_code_id', 'nrc_type_id', 'nrc_number', 'other_nrc')
    def _compute_nrc(self):
        for rec in self:
            if rec.nrc_type == 'nrc':
                rec.nrc = f"{rec.state_code_id.code}/{rec.township_code_id.name}({rec.nrc_type_id.name}){rec.nrc_number}"
            else:
                rec.nrc = rec.other_nrc

    @api.depends('total_points')
    def _compute_membership_level(self):
        for rec in self:
            if rec.total_points <= 100000:
                rec.membership_level = 'Silver'
            elif rec.total_points <= 500000:
                rec.membership_level = 'Gold'
            elif rec.total_points <= 1000000:
                rec.membership_level = 'Platinum'
            elif rec.total_points <= 20000000:
                rec.membership_level = 'Diamond'
            else:
                rec.membership_level = 'Black'

    @api.depends('point_history_ids.total_points','point_history_ids.state')
    def _compute_points(self):
        for rec in self:
            rec.total_points = sum(line.total_points for line in rec.point_history_ids if line.state == 'confirm')
