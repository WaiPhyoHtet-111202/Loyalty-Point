from odoo import api, fields, models

class ConfirmationCancel(models.TransientModel):
    _name = 'confirmation.cancel'
    _description = 'Confirmation Cancel'

    def action_cancel(self):
        active_id = self.env.context.get('active_id')
        active_model = self.env.context.get('active_model')
        active_record = self.env[active_model].browse(active_id)
        active_record.state = 'cancel'