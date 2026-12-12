from odoo import fields, models


class ProductPublicCategory(models.Model):
    _inherit = 'product.public.category'

    is_home = fields.Boolean(string='Show on Homepage', default=False)
