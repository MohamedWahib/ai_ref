# -*- coding: utf-8 -*-

from odoo import api, models


class WebsiteSnippetFilter(models.Model):
    _inherit = 'website.snippet.filter'

    @api.model
    def _get_products_exclude_out_of_stock_domain(self):
        if 'stock.quant' not in self.env.registry:
            return []
        ProductProduct = self.env['product.product']
        for field_name in ('free_qty', 'is_storable', 'allow_out_of_stock_order'):
            field = ProductProduct._fields.get(field_name)
            if not field:
                return []
            if field.search is None:
                return []
        return ['|',
                ('is_storable', '=', False),
                '|',
                ('allow_out_of_stock_order', '=', True),
                ('free_qty', '>', 0)]

    @api.model
    def _get_website_stock_warehouse_id(self):
        website = self.env['website'].get_current_website()
        if not website or 'warehouse_id' not in website._fields:
            return False
        return website.warehouse_id.id if website.warehouse_id else False

    @api.model
    def _is_sellable_on_website(self, product, warehouse_id):
        if not product.is_storable or product.allow_out_of_stock_order:
            return True
        return product.sudo().with_context(warehouse_id=warehouse_id).free_qty > 0

    @api.model
    def _post_filter_out_of_stock(self, values):
        if not values or not self._get_products_exclude_out_of_stock_domain():
            return values
        warehouse_id = self._get_website_stock_warehouse_id()
        filtered = []
        for value in values:
            product = value.get('_record')
            if (
                product and product._name == 'product.product'
                and not self._is_sellable_on_website(product, warehouse_id)
            ):
                continue
            filtered.append(value)
        return filtered

    def _prepare_values(self, limit=None, search_domain=None, **options):
        if (self.model_name or options.get('res_model')) == 'product.product':
            stock_domain = self._get_products_exclude_out_of_stock_domain()
            if stock_domain:
                search_domain = (search_domain or []) + stock_domain

        fetch_limit = limit * 3 if limit else None

        values = super()._prepare_values(limit=fetch_limit, search_domain=search_domain, **options)
        filtered_values = self._post_filter_out_of_stock(values)

        return filtered_values[:limit] if limit else filtered_values

    @api.model
    def _get_products(self, mode, **kwargs):
        return self._post_filter_out_of_stock(super()._get_products(mode, **kwargs))

    def _filter_records_to_values(self, records, **options):
        res = super()._filter_records_to_values(records, **options)
        if (
            (self.model_name or options.get('res_model')) != 'product.product'
            or options.get('is_sample')
        ):
            return res

        website = self.env['website'].get_current_website()
        templates = self.env['product.template'].browse({
            record.get('_record').product_tmpl_id.id
            for record in res
            if record.get('_record') and record['_record']._name == 'product.product'
        })
        sales_prices = templates._get_sales_prices(website)
        if sales_prices:
            for res_product in res:
                product = res_product.get('_record')
                if not product or product._name != 'product.product':
                    continue
                price_vals = sales_prices.get(product.product_tmpl_id.id)
                if not price_vals:
                    continue
                if 'price_reduce' in price_vals:
                    res_product['price'] = price_vals['price_reduce']
                if 'base_price' in price_vals:
                    res_product['base_price'] = price_vals['base_price']
        return res
