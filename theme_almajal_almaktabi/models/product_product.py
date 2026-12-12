# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import models


class ProductProduct(models.Model):
    _inherit = 'product.product'

    def _search_free_qty(self, operator, value):
        """Run the free-quantity search as superuser.

        The storefront's out-of-stock filtering searches
        `product_variant_ids.free_qty` (shop grid) and `free_qty` (dynamic
        product snippets). Computing `free_qty` for a kit — a storable
        product with a phantom BoM — explodes its Bill of Materials and reads
        `mrp.bom` (mrp/models/product.py:_compute_quantities_dict). An
        anonymous visitor has no read access to `mrp.bom`, so evaluating the
        domain as the public user raises:

            "You are not allowed to access 'Bill of Material' (mrp.bom)
             records."

        The availability computation is therefore elevated. This mirrors core
        in website_sale_stock, where `_is_sold_out()` sudo()s the product
        before reading its availability.

        Only the resulting variant ids travel back to the caller: the returned
        domain is a plain `('id', 'in', ...)` list, so the outer search keeps
        enforcing its own access rules and record rules on the main model.
        """
        return super(ProductProduct, self.sudo())._search_free_qty(operator, value)
