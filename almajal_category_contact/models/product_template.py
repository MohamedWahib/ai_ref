# -*- coding: utf-8 -*-
import re
from urllib.parse import quote_plus

from odoo import models


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    def _get_category_contact_cta(self):
        """Return the contact CTA for a product whose category disables the
        website sale, or an empty dict when the product keeps its normal
        website sale behaviour.

        A category only takes part when it is flagged `x_prevent_website_sale`
        and carries a usable contact target; otherwise the card falls back to
        the standard buyable card instead of rendering a broken button. When
        several flagged categories apply, the first one (lowest id) is used.
        """
        self.ensure_one()
        category = self.public_categ_ids.filtered('x_prevent_website_sale').sorted(key='id')
        if not category:
            return {}
        category = category[:1]
        target = (category.x_contact_target or '').strip()
        if not target:
            return {}
        contact_type = category.x_contact_type or 'whatsapp'
        label = category.x_button_label or 'تواصل معنا للطلب'
        if contact_type in ('whatsapp', 'phone'):
            digits = re.sub(r'\D', '', target)
            if not digits:
                return {}
            if contact_type == 'whatsapp':
                href = 'https://wa.me/%s?text=%s' % (
                    digits,
                    quote_plus('استفسار عن: %s' % (self.display_name or self.name)),
                )
            else:
                href = 'tel:%s' % digits
        else:
            href = target
        return {
            'category_id': category.id,
            'type': contact_type,
            'label': label,
            'href': href,
        }