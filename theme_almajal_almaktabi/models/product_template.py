# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, models


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    @api.model
    def _almajal_out_of_stock_exclude_domain(self):
        """Domain hiding the sold-out products from the /shop catalog.

        Mirrors website_sale_stock `_is_sold_out()`: a storable product that is
        not allowed to be sold out of stock and has no free quantity (on-hand
        minus reserved) is considered sold out and must be hidden.

        The quantity is tested against `product.product.free_qty` through the
        `product_variant_ids` one2many, so the ORM resolves it as a relational
        (`any`) subquery and injects the condition directly in the SQL search
        domain. This keeps the page size, the total count (pager) and the
        sidebar facets exact, unlike a Python post-filter. `free_qty` is
        evaluated in the current context, so callers must inject the website
        warehouse (`warehouse_id`) to scope it to the warehouse the storefront
        sells from (see `WebsiteSaleOutOfStockFilter._shop_lookup_products`).

        `is_storable` and `allow_out_of_stock_order` are plain stored fields:
        they are searchable through their SQL column even though they carry no
        `search=` method (`Field.search` defaults to `None`). The individual
        variants' `free_qty` does have a search method (`_search_free_qty`).

        Returns [] (no filtering) whenever the stock machinery, the website
        sale stock fields or the searchable `free_qty` are unavailable, so the
        ORM search can never hit an unknown or unsearchable field.
        """
        if 'stock.quant' not in self.env.registry:
            return []
        ProductProduct = self.env['product.product']
        for model, field_name in (
            (self, 'is_storable'),
            (self, 'allow_out_of_stock_order'),
            (ProductProduct, 'free_qty'),
        ):
            field = model._fields.get(field_name)
            if not field or not (field.search or field.store or field.related):
                return []
        return ['|',
                ('is_storable', '=', False),
                '|',
                ('allow_out_of_stock_order', '=', True),
                ('product_variant_ids.free_qty', '>', 0)]

    @api.model
    def _search_get_detail(self, website, order, options):
        """Hide the sold-out products from the /shop grid and the search box.

        In Odoo 19 the catalog list is built from the `base_domain` returned
        here (through `website._search_with_fuzzy()`), not from the
        controller's `_get_shop_domain()`. The stock condition is appended here
        so browsing, searching, sorting and paginating the catalog all hide the
        products the storefront considers sold out.
        """
        res = super()._search_get_detail(website, order, options)
        stock_domain = self._almajal_out_of_stock_exclude_domain()
        if stock_domain:
            res['base_domain'] = [*res['base_domain'], stock_domain]
        return res
