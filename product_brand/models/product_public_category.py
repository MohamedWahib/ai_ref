from odoo import api, fields, models


class ProductPublicCategory(models.Model):
    _inherit = 'product.public.category'

    banner_image_ar_ids = fields.Many2many(
        'ir.attachment',
        'product_category_banner_ar_rel',
        'category_id',
        'attachment_id',
        string='Arabic Shop Banner Images',
        domain=[('mimetype', 'ilike', 'image')],
    )

    banner_image_en_ids = fields.Many2many(
        'ir.attachment',
        'product_category_banner_en_rel',
        'category_id',
        'attachment_id',
        string='English Shop Banner Images',
        domain=[('mimetype', 'ilike', 'image')],
    )