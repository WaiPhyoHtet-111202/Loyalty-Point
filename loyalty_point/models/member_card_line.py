
from dateutil.relativedelta import relativedelta

from odoo import api, fields, models,_
from odoo.exceptions import UserError, ValidationError


class MemberCardLine(models.Model):
    _name = 'member.card.line'
    _description = 'Member Card Line'
    _rec_name = 'card_number'

    card_number = fields.Char(string='Card Number',required=True)
    card_id = fields.Many2one('member.card.type',string='Card ID',required=True)
    card_type = fields.Selection(related='card_id.card_type',store=True)
    member_id = fields.Many2one('loyalty.member',string='Member',required=True)
    start_date = fields.Date(string='Start Date',default=fields.Date.today())
    expire_date = fields.Date(string='Expire Date',compute='_compute_expire_date',store=True)
    is_active = fields.Boolean(string='Is Active',compute='_compute_is_active',store=True)


    @api.depends('start_date')
    def _compute_expire_date(self):
        for rec in self:
            year_map = {'two':2,'three':3,'five':5}
            years = year_map.get(rec.card_id.limit_years,0)
            if rec.start_date:
                rec.expire_date = rec.start_date + relativedelta(years=years)
            else:
                rec.expire_date = fields.Date.today()

    @api.depends('expire_date')
    def _compute_is_active(self):
        today = fields.Date.today()
        for rec in self:
            rec.is_active = bool(rec.expire_date and rec.expire_date >= today)



    @api.constrains('card_number','card_type','expire_date','member_id')
    def _check_card_type(self):
        for rec in self:
            valid_card = self.search([('id', '!=', rec.id),('card_type','=','valid'),('member_id','=',rec.member_id.id)])
            renew_card = self.search([('id','!=',rec.id),('is_active','=',True),('member_id','=',rec.member_id.id)])
            previous_record = self.search([('id','!=',rec.id),('member_id','=',rec.member_id.id)],order='id desc',limit=1)
            if valid_card and rec.card_type == 'valid':
                raise ValidationError(_("You can't do two valid types of cards"))
            if rec.card_type == 'renew' and renew_card:
                raise ValidationError(_("You can't do renewal cards if old card is active"))
            if rec.card_type == 'renew' and previous_record.card_number != rec.card_number:
                raise ValidationError(_('You need old card number to renew card'))

    def change_active(self):
        for rec in self:
            other_record = self.search([('id','!=',rec.id),('member_id','=',rec.member_id.id)])
            if rec.card_type == 'lost':
                other_record.write({'is_active':False})

    @api.model
    def create(self, values):
        rec = super().create(values)
        rec.change_active()
        return rec

    @api.onchange("card_type")
    def _onchange_card_type(self):
        for rec in self:
            if rec.card_type == 'lost':
                rec.change_active()

    def unlink(self):
        for rec in self:
            if rec.is_active:
                raise ValidationError(_("You can't delete active card"))
        return super().unlink()







