from odoo import api, fields, models
from odoo.exceptions import ValidationError

class MemberCardType(models.Model):
    _name = 'member.card.type'
    _description = 'Member Card Type'

    name = fields.Char(required=True, string='Card Name')
    limit_years = fields.Selection([('two','2'),('three','3'),('five','5')],default='two')
    currency_id = fields.Many2one('res.currency',string='Currency',default=lambda self: self.env.user.country_id.currency_id)
    member_fees = fields.Monetary(string='Member Fees')
    card_type = fields.Selection([('valid','Valid'),('renew','Renew'),('lost','Lost')],default='valid')


    @api.constrains('card_type','limit_years')
    def _check_duplicate_member_card_type(self):
        for rec in self:
            duplicate_record = self.search([('id','!=',rec.id),('card_type','=',rec.card_type),('limit_years','=',rec.limit_years)])
            if duplicate_record:
                raise ValidationError("Member Card Type Duplicate")


