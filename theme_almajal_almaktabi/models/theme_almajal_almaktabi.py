# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import models


class ThemeAlmajalAlmaktabi(models.AbstractModel):
    _inherit = 'theme.utils'

    def _theme_almajal_almaktabi_post_copy(self, mod):
        """
        Called when the theme is installed on a website.
        Enables the header and footer templates that match the Figma design.

        Available headers:
        - website.template_header_default
        - website.template_header_hamburger
        - website.template_header_vertical
        - website.template_header_sidebar
        - website.template_header_boxed
        - website.template_header_stretch
        - website.template_header_search
        - website.template_header_sales_one
        - website.template_header_sales_two
        - website.template_header_sales_three
        - website.template_header_sales_four

        Available footers:
        - website.footer_custom
        - website.template_footer_descriptive
        - website.template_footer_centered
        - website.template_footer_links
        - website.template_footer_minimalist
        - website.template_footer_contact
        - website.template_footer_call_to_action
        - website.template_footer_headline
        """
        # Enable Sales Header 2 - has top bar + main header (closer to Figma design)
        # This header includes: top bar, logo, navigation, search, cart, user menu
        self.enable_view('website.template_header_sales_two')
        self.enable_view('website_sale_wishlist.header_wishlist_link')
        self.disable_view('website.header_call_to_action')
        self.disable_view('website_sale.search')
        # self.disable_view('website_sale.add_grid_or_list_option')
        self.disable_view('website_sale.products_categories_top')
        self.enable_view('website_sale.filter_products_price')
        self.enable_view('website_sale.products_categories')
        self.enable_view('website_sale.product_comment')
        self.enable_view('website_sale.option_collapse_products_categories')
        # Blog
        self.enable_view('website_blog.opt_blog_post_sidebar')
        self.disable_view('website_blog.opt_blog_post_archive_display')
        self.enable_view('website_blog.opt_blog_post_author_avatar_display')
        self.enable_view('website_blog.opt_blog_post_tags_display')
        self.disable_view('website_blog.opt_blog_post_breadcrumb')
        self.disable_view('website_blog.opt_blog_post_read_next')
        # Enable Contact Footer - includes contact info, links, and social icons
        # Best match for the Figma design footer layout
        self.enable_view('website.template_footer_contact')
