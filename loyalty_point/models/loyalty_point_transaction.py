from odoo import api, fields, models, _
from odoo.exceptions import UserError,ValidationError


class LoyaltyPointTransaction(models.Model):
    _name = 'point.transaction'
    _description = 'Loyalty Point Transaction'

    member_id = fields.Many2one('loyalty.member', string='Member', required=True)
    member_card_id = fields.Many2one('member.card.line', string='Card ID', compute='_compute_member_card_id',
                                     store=True)
    nrc = fields.Char(related='member_id.nrc', string='NRC', store=True)
    merchant_id = fields.Many2one('merchant.merchant', string='Merchant',
                                  default=lambda self: self.env.user.employee_id.merchant_id, readonly=True)
    branch_id = fields.Many2one('branch.branch', string='Branch', required=True,
                                domain="[('merchant_id','=',merchant_id)]",
                                default=lambda self: self.env.user.employee_id.branch_id)
    type = fields.Selection(
        [('reward', 'Reward Point'), ('redeem', 'Redeem'), ('plus', 'Adjustment Plus'), ('minus', 'Adjustment Minus')])
    reward_setting_id = fields.Many2one('reward.point', string='Reward Point', domain="[('branch_ids','in',branch_id)]")
    redeem_setting_id = fields.Many2one('cash.exchange.point', string='Cash Exchange Setting',
                                        domain="[('branch_ids','in',branch_id)]")
    currency_id = fields.Many2one('res.currency', string='Currency')
    total_spending_amount = fields.Monetary(string="Spending Amount")
    discount_percentage = fields.Float(related='reward_setting_id.discount_percentage', string='Discount Percentage')
    discount_amount = fields.Monetary(string="Discount Amount", compute="_compute_discount_amount")
    net_paid_amount = fields.Monetary(string="Net Paid Amount", compute='_compute_net_paid_amount')
    point_percentage = fields.Float(string='Point Percentage', related='reward_setting_id.reward_point_percentage')
    point = fields.Float(string='Points', compute='_compute_point', digits=(16, 0))
    exchange_point = fields.Float(related='redeem_setting_id.exchange_points', string='Exchange Points', digits=(16, 0))
    exchange_cash = fields.Monetary(related="redeem_setting_id.exchange_kyats", string='Cash Exchange Cash')
    adjustment_plus = fields.Float(string='Adjustment Plus', digits=(16, 0))
    adjustment_minus = fields.Float(string='Adjustment Minus', digits=(16, 0))
    state = fields.Selection([('draft', 'Draft'), ('confirm', 'Confirm'), ('cancel', 'Cancel')], default='draft')
    total_points = fields.Float(string='Total Points', compute='_compute_total_points', store=True, digits=(16, 0))
    member_point = fields.Float(related='member_id.total_points', digits=(16, 0))
    employee_id = fields.Many2one('hr.employee',default=lambda self: self.env.user.employee_id)



    @api.depends('member_id', 'member_id.member_card_line_ids.is_active')
    def _compute_member_card_id(self):
        for rec in self:
            if not rec.member_id:
                rec.member_card_id = False
                continue
            active_card = rec.member_id.member_card_line_ids.filtered('is_active')
            if active_card:
                rec.member_card_id = active_card
            else:
                raise UserError(_("This customer have no active card"))

    @api.depends('total_spending_amount', 'discount_percentage')
    def _compute_discount_amount(self):
        for rec in self:
            if rec.total_spending_amount and rec.discount_percentage:
                rec.discount_amount = rec.total_spending_amount * rec.discount_percentage / 100
            else:
                rec.discount_amount = 0

    @api.depends('total_spending_amount', 'discount_amount')
    def _compute_net_paid_amount(self):
        for rec in self:
            if rec.total_spending_amount and rec.discount_amount:
                rec.net_paid_amount = rec.total_spending_amount - rec.discount_amount
            else:
                rec.net_paid_amount = 0

    @api.depends('type', 'net_paid_amount', 'point_percentage')
    def _compute_point(self):
        for rec in self:
            if rec.net_paid_amount and rec.point_percentage:
                rec.point = rec.net_paid_amount * rec.point_percentage / 100
            else:
                rec.point = 0

    @api.onchange('type')
    def onchange_type(self):
        for rec in self:
            rec.reward_setting_id = False
            rec.total_spending_amount = False
            rec.redeem_setting_id = False
            rec.adjustment_minus = False
            rec.adjustment_plus = False

    def action_confirm(self):
        for rec in self:
            if rec.exchange_point and rec.exchange_point > rec.member_point:
                raise ValidationError(_("Not Enough Points for redeem"))
            if rec.adjustment_minus and rec.adjustment_minus > rec.member_point:
                raise ValidationError(_("Not Enough Points for adjustment"))
            rec.state = 'confirm'
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'type': 'success',
                'sticky': False,
                'message': _("Confirmation has been successfully"),
                'next': {'type': 'ir.actions.act_window_close'},
            }
        }

    def action_wizard_cancel(self):
        return {
            'type' : 'ir.actions.act_window',
            'name' : 'Cancel',
            'view_mode': 'form',
            'res_model': 'confirmation.cancel',
            'target': 'new',
        }

    @api.depends('point','exchange_point','adjustment_plus','adjustment_minus')
    def _compute_total_points(self):
        for rec in self:
            if rec.point > 0:
                rec.total_points = rec.point
            elif rec.exchange_point > 0:
                rec.total_points = -rec.exchange_point
            elif rec.adjustment_plus > 0:
                rec.total_points = rec.adjustment_plus
            elif rec.adjustment_minus > 0:
                rec.total_points = -rec.adjustment_minus
            else:
                rec.total_points = 0

    def write(self, values):
        for rec in self:
            if rec.state == 'confirm':
                raise UserError(_("You can't update record after confirm"))
        return super(LoyaltyPointTransaction, self).write(values)
