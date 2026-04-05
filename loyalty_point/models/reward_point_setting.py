from odoo import api, fields, models,_
from odoo.exceptions import ValidationError
class RewardPointSetting(models.Model):
    _name = 'reward.point'
    _description = 'Reward Point'

    name = fields.Char(string='Name',required=True)
    discount_percentage = fields.Float(string='Discount Percentage',required=True)
    reward_point_percentage = fields.Float(string='Reward Point',required=True)
    merchant_id = fields.Many2one('merchant.merchant',string='Merchant',required=True)
    branch_ids = fields.Many2many('branch.branch',string='Branch',required=True,domain="[('merchant_id','=',merchant_id)]")

    @api.onchange('merchant_id')
    def _onchange_merchant_id(self):
        for rec in self:
            rec.branch_ids = False

    @api.constrains('discount_percentage')
    def _check_discount_percentage(self):
        for rec in self:
            if not 0 < rec.discount_percentage <= 100:
                raise ValidationError(_('Discount percentage must be between 0 and 100'))

    @api.constrains('reward_point_percentage')
    def _check_reward_point_percentage(self):
        for rec in self:
            if not 0 < rec.reward_point_percentage <= 100:
                raise ValidationError(_('Reward point percentage must be between 0 and 100'))

    @api.constrains('branch_ids')
    def _check_branch_ids(self):
        for rec in self:
            duplicate_branch = self.search([('id','!=',rec.id),('merchant_id','=',rec.merchant_id.id),('branch_ids','in',rec.branch_ids.ids)])
            if duplicate_branch:
                raise ValidationError(_('Branch is already exist'))