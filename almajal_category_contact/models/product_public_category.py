# -*- coding: utf-8 -*-
from odoo import fields, models


class ProductPublicCategory(models.Model):
    _inherit = 'product.public.category'

    x_prevent_website_sale = fields.Boolean(
        string="Disable Website Sale & Show Contact Button",
        help="When enabled, the products assigned to this category no longer "
             "show their price or an \"Add to Cart\" button on the website. "
             "Instead, a custom contact button is rendered (WhatsApp, phone "
             "call or a custom URL, see the contact fields below).",
    )
    x_contact_type = fields.Selection(
        selection=[
            ('whatsapp', 'WhatsApp'),
            ('phone', 'Phone Call'),
            ('link', 'Custom Page/URL'),
        ],
        string="Contact Type",
        default='whatsapp',
        help="How a customer gets in touch for this category's products.",
    )
    x_contact_target = fields.Char(
        string="Phone Number / WhatsApp Number / Target URL",
        help="WhatsApp/call number to reach (country code included, no leading "
             "'+'), or a full URL when the contact type is \"Custom Page/URL\". "
             "The number may be typed with spaces or '+' signs; they are "
             "stripped before the link is built.",
    )
    x_button_label = fields.Char(
        string="Button Text",
        default="تواصل معنا للطلب",
        translate=True,
    )