from odoo import api, fields, models
from odoo.exceptions import ValidationError
class Branch(models.Model):
    _name = 'branch.branch'
    _description = 'Branch'

    name = fields.Char(string='Branch Name',required=True)
    merchant_id = fields.Many2one('merchant.merchant',required=True)
    phone = fields.Char(string='Phone Number',required=True)
    street = fields.Char(string='Street Address')
    city = fields.Char(string='City')
    country_id = fields.Many2one('res.country',string='Country',default=lambda self: self.env.user.company_id.country_id)
    state_id = fields.Many2one('res.country.state',string='State',domain="[('country_id','=',country_id)]")
    category = fields.Selection([('retail','Retail'),('bank','Bank'),('hotel','Hotel')],string='Category')



    @api.constrains('name')
    def _check_name(self):
        for rec in self:
            duplicate = self.search([('id','!=',rec.id),('name','=',rec.name),('merchant_id','=',rec.merchant_id.id),('category','=',rec.category)])
            if duplicate:
                raise ValidationError('Branch name already exists')

    @api.constrains('phone')
    def _check_phone(self):
        for rec in self:
            duplicate = self.search([('id','!=',rec.id),('phone','=',rec.phone)])
            if duplicate or len(rec.phone) > 11:
                raise ValidationError('Invalid Phone Number')