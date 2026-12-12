from odoo import fields, models


class ResPartner(models.Model):
    _inherit = 'res.partner'

    is_primary_delivery = fields.Boolean(
        string='Default Delivery Address',
        default=False,
    )
    use_delivery_as_billing = fields.Boolean(
        string='Use Delivery as Billing',
        default=True,
    )
