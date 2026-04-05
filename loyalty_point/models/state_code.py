from odoo import api, fields, models


class StateCode(models.Model):
    _name = 'state.code'
    _description = 'State Code'
    _rec_name = 'code'

    code = fields.Integer('State Code', required=True)