from odoo import models, fields, api
from datetime import date, timedelta

class AccountPaymentAchBatch(models.Model):
    _name = 'account.payment.ach.batch'

    name = fields.Char(compute='_compute_name', store=True, precompute=True)
    payment_names = fields.Text(string='Payment Advance IDs')
    payment_ids = fields.One2many(string='Payment IDs', comodel_name='account.payment', inverse_name='ach_batch_id')
    date = fields.Date(string='Batch Date')

    def _compute_name(self):
        for batch in self:
            batch.name = self.env['ir.sequence'].next_by_code('account.payment.ach.batch')

    def button_run_batch(self):
        self._validate_payment_names()
        payment_names = ','.split(self.payment_names)
        res = self._mock_api_call(payment_names)
        payment_vals = self._prepare_payment_vals(res)
        self.payment_ids = self.env['account.payment'].create(payment_vals)
        self.payment_names = False
        #TODO: handle other payment states

    def _validate_payment_names(self):
        # TODO: implement input check
        pass

    def action_view_payments(self):
        return {
            'name': "Filter",
            'type': 'ir.actions.act_window',
            'view_mode': 'list,form',
            'res_model': 'account.payment',
            'domain': [('id','in',self.payment_ids.ids)]
        }

    def _prepare_payment_vals(self, data):
        STATE_MAP = {
            'yes': 'paid',
            'no': 'rejected'
        }
        res = []
        for payment in data:
            res.append({
                'payment_name': payment.get('name'),
                'state': STATE_MAP.get(payment['state'], 'in_process'),
                'amount': payment.get('amount', 0),
                'date': payment.get('date'),
                'message': payment.get('message', '')
            })
        return res

    def _mock_api_call(self, payment_names):
        return [
            {
                'name': 'PAY1',
                'state': 'yes',
                'amount': 1000,
                'date': date.today()
            },
            {
                'name': 'PAY2',
                'state': 'no',
                'amount': 300,
                'date': date.today() - timedelta(days=5),
                'message': 'not enough funds'
            }
        ]

