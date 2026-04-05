from odoo import api, fields, models

class TownshipCode(models.Model):
    _name = 'township.code'
    _description = 'Township Code'

    code_id = fields.Many2one('state.code', string='State Code',required=True)
    name = fields.Char(string='Township Code',required=True)