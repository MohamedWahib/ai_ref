# -*- coding: utf-8 -*-

import json
import logging

from odoo import http
from odoo.fields import Domain
from odoo.http import request, route
from odoo.addons.website_sale.controllers.main import WebsiteSale
from odoo.addons.website_sale_wishlist.controllers.main import WebsiteSaleWishlist
from odoo.addons.auth_signup.controllers.main import AuthSignupHome
from odoo.addons.portal.controllers.portal import CustomerPortal

_logger = logging.getLogger(__name__)


class WebsiteSaleOutOfStockFilter(WebsiteSale):
    """Hide the sold-out products from the /shop catalog.

    In Odoo 19 the product grid is built by ``website._search_with_fuzzy()``
    through ``product.template._search_get_detail()``; the controller's
    ``_get_shop_domain()`` only feeds the price / category / attribute side
    queries. The grid itself is therefore patched model-side in
    ``theme_almajal_almaktabi.models.product_template``, while
    ``_get_shop_domain()`` is patched here so the price range and the
    attribute / category filters stay consistent with the visible products.
    """

    def _shop_lookup_products(self, options, post, search, website):
        # Scope the availability to the warehouse the website sells from, so
        # that the variants' ``free_qty`` is evaluated on that single warehouse
        # exactly like ``website._get_product_available_qty()`` does.
        if 'warehouse_id' in website._fields and website.warehouse_id:
            warehouse_id = website.warehouse_id.id
            # ``website`` was materialized with the request env of an earlier
            # line, so updating ``request.env`` alone would not scope the grid
            # search; both are updated: the recordset for the grid, the request
            # env for the ``_get_shop_domain()`` side queries run afterwards.
            website = website.with_context(warehouse_id=warehouse_id)
            request.update_context(warehouse_id=warehouse_id)
        return super()._shop_lookup_products(options, post, search, website)

    def _get_shop_domain(self, search, category, attribute_value_dict, search_in_description=True):
        domain = super()._get_shop_domain(
            search,
            category,
            attribute_value_dict,
            search_in_description=search_in_description,
        )
        stock_domain = request.env['product.template']._almajal_out_of_stock_exclude_domain()
        if stock_domain:
            domain = Domain.AND([domain, stock_domain])
        return domain


class WebsiteSaleWishlistNoRedirect(WebsiteSaleWishlist):

    @route(['/shop/wishlist'], type='http', auth="public", website=True, sitemap=False)
    def get_wishlist(self, count=False, **kw):
        values = request.env['product.wishlist'].with_context(display_default_code=False).current()
        if count:
            return request.make_response(json.dumps(values.mapped('product_id').ids))

        if not len(values):
            return request.render("website_sale_wishlist.product_wishlist", dict(wishes=values))

        return request.render("website_sale_wishlist.product_wishlist", dict(wishes=values))


class CustomerPortalBirthday(CustomerPortal):

    def _get_optional_fields(self):
        return super()._get_optional_fields() + ['birthday', 'gender']


class AuthSignupPhoneExtend(AuthSignupHome):

    @http.route()
    def web_auth_signup(self, *args, **kw):
        return super().web_auth_signup(*args, **kw)

    def get_auth_signup_qcontext(self):
        qcontext = super().get_auth_signup_qcontext()
        if 'phone' in request.params:
            qcontext['phone'] = request.params.get('phone')
        if not qcontext.get('phone'):
            country = request.env.company.sudo().country_id
            if country and country.phone_code:
                qcontext['default_phone_code'] = '+%d' % country.phone_code
        return qcontext

    def _prepare_signup_values(self, qcontext):
        values = super()._prepare_signup_values(qcontext)
        if qcontext.get('phone'):
            values['phone'] = qcontext.get('phone')
        return values
