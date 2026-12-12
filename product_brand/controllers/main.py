from werkzeug.exceptions import Forbidden as WerkzeugForbidden
from odoo.fields import Domain
from odoo import http
from odoo.http import request
from odoo.addons.website_sale.controllers.main import WebsiteSale
from odoo.addons.portal.controllers.portal import CustomerPortal



class WebsiteSaleBrand(WebsiteSale):

    def _get_search_options(self, category=None, attribute_value_dict=None, tags=None,
                        min_price=0.0, max_price=0.0, conversion_rate=1, **post):
        options = super()._get_search_options(
            category=category, attribute_value_dict=attribute_value_dict, tags=tags,
            min_price=min_price, max_price=max_price,
            conversion_rate=conversion_rate, **post,
        )
        brand = request.httprequest.args.get('brand')
        if brand:
            options['brand'] = brand
        return options

    def _get_shop_domain(self, search, category, attribute_value_dict, search_in_description=True):
        domain = super()._get_shop_domain(
            search, category, attribute_value_dict, search_in_description
        )
        
        brand = request.httprequest.args.get('brand')
        if brand:
            try:
                brand_id = int(brand)
                domain = Domain.AND([
                    domain,
                    Domain('brand_id', '=', brand_id),
                ])
            except (ValueError, TypeError):
                pass
        
        return domain

    def _shop_get_query_url_kwargs(self, search, min_price, max_price, order=None, tags=None, **kwargs):
        result = super()._shop_get_query_url_kwargs(search,min_price,max_price,order=order,tags=tags,**kwargs)
        brand = request.httprequest.args.get('brand')
        if brand:
            result['brand'] = brand
        return result


    def _get_additional_shop_values(self, values, **kwargs):
        """Add brand data to shop template values for Odoo 19."""
        result = super()._get_additional_shop_values(values, **kwargs)
        
        Brand = request.env['product.brand']
        all_brands = Brand.sudo().search([
            ('website_published', '=', True),
            ('product_ids', '!=', False),
        ])
        
        brand_id = request.httprequest.args.get('brand')
        current_brand = False
        if brand_id:
            try:
                current_brand = Brand.sudo().browse(int(brand_id)).exists()
            except (ValueError, TypeError):
                pass
        
        result.update({
            'all_brands': all_brands,
            'current_brand': current_brand,
        })
        
        return result

class AddressPortal(CustomerPortal):
    """Add address_count to portal home."""

    def _prepare_home_portal_values(self, counters):
        values = super()._prepare_home_portal_values(counters)
        if 'address_count' in counters:
            partner = request.env.user.partner_id.commercial_partner_id
            count = request.env['res.partner'].sudo().search_count([
                ('parent_id', '=', partner.id),
                # ('type', 'in', ['delivery', 'invoice']),
                ('active', '=', True),
            ])
            values['address_count'] = count + 1  # +1 for main address
        return values
    
# class AddressPortal(CustomerPortal):

#     def _prepare_home_portal_values(self, counters):
#         values = super()._prepare_home_portal_values(counters)
#         if 'address_count' in counters:
#             partner = request.env.user.partner_id.commercial_partner_id
#             count = request.env['res.partner'].sudo().search_count([
#                 ('parent_id', '=', partner.id),
#                 ('type', 'in', ['delivery', 'invoice']),
#                 ('active', '=', True),
#             ])
#             values['address_count'] = count + 1  # +1 for main address
#         return values

#     @http.route(['/my/addresses'], type='http', auth='user', website=True)
#     def portal_my_addresses(self, **kwargs):
#         partner = request.env.user.partner_id.commercial_partner_id
#         # If returning from billing form, make billing visible
#         if kwargs.get('show_billing'):
#             partner.sudo().write({'use_delivery_as_billing': False})
#         child_delivery = request.env['res.partner'].sudo().search([
#             ('parent_id', '=', partner.id),
#             ('type', '=', 'delivery'),
#             ('active', '=', True),
#         ])
#         invoice_addresses = request.env['res.partner'].sudo().search([
#             ('parent_id', '=', partner.id),
#             ('type', '=', 'invoice'),
#             ('active', '=', True),
#         ])
#         has_primary_delivery = any(child_delivery.mapped('is_primary_delivery'))
#         return request.render('product_brand.portal_my_addresses', {
#             'partner': partner,
#             'child_delivery': child_delivery,
#             'invoice_addresses': invoice_addresses,
#             'use_delivery_as_billing': partner.use_delivery_as_billing,
#             'has_primary_delivery': has_primary_delivery,
#             'page_name': 'addresses',
#         })

#     @http.route(['/my/addresses/delete/<int:address_id>'], type='http', auth='user',
#                 website=True, methods=['POST'])
#     def portal_address_delete(self, address_id, **kwargs):
#         partner = request.env.user.partner_id.commercial_partner_id
#         addr = request.env['res.partner'].sudo().search([
#             ('id', '=', address_id),
#             ('parent_id', '=', partner.id),
#             ('active', '=', True),
#         ], limit=1)
#         if addr:
#             addr.write({'active': False})
#         return request.redirect('/my/addresses')

#     @http.route(['/my/addresses/use-delivery-billing'], type='http', auth='user',
#                 website=True, methods=['POST'])
#     def portal_use_delivery_as_billing(self, **kwargs):
#         """Toggle billing preference — hides or shows billing address cards.
#         Billing addresses are NOT archived; they remain in the DB."""
#         partner = request.env.user.partner_id.commercial_partner_id
#         partner.sudo().write({
#             'use_delivery_as_billing': not partner.use_delivery_as_billing,
#         })
#         return request.redirect('/my/addresses')

#     @http.route(['/my/addresses/set-main/<int:address_id>'], type='http', auth='user',
#                 website=True, methods=['POST'])
#     def portal_address_set_main(self, address_id, **kwargs):
#         """Mark a delivery address as the default.
#         If address_id == partner.id (main partner), clears all child primary flags (reverts to main).
#         Does NOT archive any address or copy fields."""
#         partner = request.env.user.partner_id.commercial_partner_id
#         # Always clear all child primary flags first
#         siblings = request.env['res.partner'].sudo().search([
#             ('parent_id', '=', partner.id),
#             ('type', '=', 'delivery'),
#             ('active', '=', True),
#         ])
#         siblings.write({'is_primary_delivery': False})
#         # If not the main partner itself, mark the chosen child as primary
#         if address_id != partner.id:
#             addr = request.env['res.partner'].sudo().search([
#                 ('id', '=', address_id),
#                 ('parent_id', '=', partner.id),
#                 ('type', '=', 'delivery'),
#                 ('active', '=', True),
#             ], limit=1)
#             if addr:
#                 addr.write({'is_primary_delivery': True})
#         return request.redirect('/my/addresses')


# class WebsiteSalePortalAddress(WebsiteSale):
#     """Override /shop/address to work without an active cart when coming from the portal."""

#     @http.route()
#     def address(self, **kw):
#         callback = kw.get('callback', '')
#         if not callback.startswith('/my/'):
#             return super().address(**kw)
#         if request.website.is_public_user():
#             return request.redirect('/web/login?redirect=/my/addresses')
#         return self._portal_address(**kw)

#     def _portal_address(self, **kw):
#         """Render and process the address form without requiring a sale order."""
#         Partner = request.env['res.partner'].with_context(show_address=1).sudo()
#         current_partner = request.env.user.partner_id.commercial_partner_id

#         partner_id = int(kw.get('partner_id', -1))
#         mode_str = kw.get('mode', 'shipping')
#         values, errors = {}, {}
#         can_edit_vat = False

#         # Determine mode and load existing address for edit
#         if partner_id == -1:
#             mode = ('new', mode_str)
#         elif partner_id > 0:
#             mode = ('edit', mode_str)
#             partner = Partner.browse(partner_id)
#             # Security: verify partner belongs to the logged-in user
#             allowed_ids = set(Partner.search(
#                 [('id', 'child_of', current_partner.ids)]
#             ).ids) | {current_partner.id}
#             if partner_id not in allowed_ids:
#                 return request.redirect('/my/addresses')
#             values = partner
#             can_edit_vat = partner.can_edit_vat()
#         else:
#             return request.redirect('/my/addresses')

#         # POST: validate and save
#         if 'submitted' in kw and request.httprequest.method == 'POST':
#             pre_values = self.values_preprocess(kw)
#             errors, error_msg = self.checkout_form_validate(mode, kw, pre_values)

#             if not errors:
#                 # Build postprocess dict manually — skip order dependency
#                 authorized_fields = request.env['ir.model']._get(
#                     'res.partner')._get_form_writable_fields()
#                 post = {k: v for k, v in pre_values.items()
#                         if k in authorized_fields and v is not None}

#                 if mode[0] == 'new':
#                     post['parent_id'] = current_partner.id
#                     post['type'] = 'delivery' if mode_str == 'shipping' else 'invoice'
#                     post['company_id'] = request.website.company_id.id
#                     lang = request.lang.code
#                     if lang in request.website.mapped('language_ids.code'):
#                         post['lang'] = lang

#                 saved_id = self._checkout_form_save(mode, post, kw)
#                 if not isinstance(saved_id, WerkzeugForbidden):
#                     return request.redirect(kw.get('callback') or '/my/addresses')
#             else:
#                 errors['error_message'] = error_msg
#                 values = kw

#         # GET (or POST with errors): render the address form
#         render_values = {
#             'website_sale_order': request.env['sale.order'],
#             'partner_id': partner_id,
#             'mode': mode,
#             'checkout': values,
#             'can_edit_vat': can_edit_vat,
#             'error': errors,
#             'callback': kw.get('callback'),
#             'only_services': False,
#             'account_on_checkout': request.website.account_on_checkout,
#             'is_public_user': False,
#             'is_public_order': False,
#             'use_same': False,
#         }
#         render_values.update(self._get_country_related_render_values(kw, render_values))
#         return request.render('website_sale.address', render_values)

#     def _checkout_form_save(self, mode, checkout, all_values):
#         """Override edit-mode security check to not require an active cart."""
#         callback = all_values.get('callback', '')
#         if mode[0] != 'edit' or not callback.startswith('/my/'):
#             return super()._checkout_form_save(mode, checkout, all_values)
#         # Portal edit: bypass order-based security — already validated in _portal_address
#         Partner = request.env['res.partner']
#         partner_id = int(all_values.get('partner_id', 0))
#         if partner_id:
#             current_partner = request.env.user.partner_id.commercial_partner_id
#             allowed_ids = set(Partner.sudo().search(
#                 [('id', 'child_of', current_partner.ids)]
#             ).ids) | {current_partner.id}
#             if partner_id not in allowed_ids:
#                 return WerkzeugForbidden()
#             Partner.browse(partner_id).sudo().write(checkout)
#         return partner_id

#     def _get_country_related_render_values(self, kw, render_values):
#         """Handle empty-order case (portal mode) by skipping order.ensure_one() calls."""
#         order = render_values.get('website_sale_order')
#         if order is None or order:
#             # Normal checkout: order exists, use parent method
#             return super()._get_country_related_render_values(kw, render_values)
#         # Portal mode: no cart — compute country values without order
#         mode = render_values['mode']
#         checkout = render_values['checkout']
#         country = request.env['res.country']
#         if hasattr(checkout, 'country_id'):
#             country = checkout.country_id
#         elif isinstance(checkout, dict) and checkout.get('country_id'):
#             try:
#                 country = request.env['res.country'].browse(int(checkout['country_id'])).exists()
#             except (ValueError, TypeError):
#                 pass
#         if not country:
#             country = request.env.user.partner_id.commercial_partner_id.country_id
#         if not country:
#             country = request.website.user_id.sudo().country_id
#         return {
#             'country': country,
#             'country_states': country.get_website_sale_states(mode=mode[1]),
#             'countries': country.get_website_sale_countries(mode=mode[1]),
#         }
