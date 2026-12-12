from odoo import fields, models


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    brand_id = fields.Many2one('product.brand', string='Brand', index=True)

    def _search_get_detail(self, website, order, options):
        result = super()._search_get_detail(website, order, options)
        brand = options.get('brand')
        if brand:
            try:
                result['base_domain'].append([('brand_id', '=', int(brand))])
            except (ValueError, TypeError):
                pass
        return result
