from odoo import api, fields, models
class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    merchant_id = fields.Many2one('merchant.merchant',string='Merchant')
    branch_id = fields.Many2one('branch.branch',string='Branch',domain="[('merchant_id','=',merchant_id)]")