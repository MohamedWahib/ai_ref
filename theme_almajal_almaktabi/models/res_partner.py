# -*- coding: utf-8 -*-

from odoo import fields, models


class ResPartner(models.Model):
    _inherit = 'res.partner'

    birthday = fields.Date(string='Birthday')
    gender = fields.Selection([
        ('male', 'Male'),
        ('female', 'Female'),
    ], string='Gender')
    website_show_as_client = fields.Boolean(
        string='Show as Client on Website',
        default=False,
    )
    website_client_sequence = fields.Integer(
        string='Website Client Sequence',
        default=10,
    )
    website_client_logo_url = fields.Char(
        string='Client Logo URL',
    )

    def _get_frontend_writable_fields(self):
        return super()._get_frontend_writable_fields() | {'birthday', 'gender'}
