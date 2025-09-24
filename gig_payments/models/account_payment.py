from odoo import models, fields


class AccountPayment(models.Model):
    _inherit = 'account.payment'

    ach_batch_id = fields.Many2one(comodel_name='account.payment.ach.batch')
    message = fields.Char(readonly=True)
    payment_name = fields.Char(readonly=True)
