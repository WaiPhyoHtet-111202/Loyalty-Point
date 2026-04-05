from odoo import api, fields, models

class NrcType(models.Model):
    _name = 'nrc.type'
    _description = 'NRC Type'

    name = fields.Char(string='NRC Type')