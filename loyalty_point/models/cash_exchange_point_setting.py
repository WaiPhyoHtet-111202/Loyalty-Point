from odoo import api, fields, models,_
from odoo.exceptions import ValidationError


class CashExchangePoint(models.Model):
    _name = 'cash.exchange.point'
    _description = 'Cash Exchange Point'

    name = fields.Char(string='Name',required=True)
    currency_id = fields.Many2one('res.currency',string='Currency',required=True)
    exchange_kyats = fields.Monetary(string='Exchange Kyats',required=True)
    exchange_points = fields.Float(string='Exchange Points', required=True, digits=(16, 0))
    merchant_id = fields.Many2one('merchant.merchant',string='Merchant',required=True)
    branch_ids = fields.Many2many('branch.branch',string='Branch',required=True,domain="[('merchant_id','=',merchant_id)]")

    @api.onchange('merchant_id')
    def onchange_merchant_id(self):
        for rec in self:
            rec.branch_ids = False


    @api.constrains('exchange_kyats','exchange_points')
    def _check_point_kyats(self):
        for rec in self:
            if rec.exchange_kyats <= 0 or rec.exchange_points <= 0:
                raise ValidationError(_("Exchange is must greater than 0"))

    @api.constrains('branch_ids')
    def _check_branch_ids(self):
        for rec in self:
            duplicate_branch = self.search([('id','!=',rec.id),('merchant_id','=',rec.merchant_id.id),('branch_ids','in',rec.branch_ids.ids)])
            if duplicate_branch:
                raise ValidationError(_("Duplicate Branch IDs"))
