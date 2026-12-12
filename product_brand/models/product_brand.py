from odoo import api, fields, models


class ProductBrand(models.Model):
    _name = 'product.brand'
    _description = 'Product Brand'
    _order = 'sequence, name'

    name = fields.Char(required=True, translate=True)
    image = fields.Image(max_width=256, max_height=256)
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)
    website_published = fields.Boolean(string='Published on Website', default=True)
    product_ids = fields.One2many('product.template', 'brand_id', string='Products')
    product_count = fields.Integer(compute='_compute_product_count', string='Product Count')

    @api.depends('product_ids')
    def _compute_product_count(self):
        for brand in self:
            brand.product_count = len(brand.product_ids)
