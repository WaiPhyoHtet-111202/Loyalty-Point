from odoo import api, fields, models
class Merchant(models.Model):
    _name = 'merchant.merchant'
    _description = 'Merchant'
    _inherit = ['image.mixin']

    name = fields.Char(string='Merchant Name',required=True)
    branch_ids = fields.One2many('branch.branch', 'merchant_id', string='Branch')