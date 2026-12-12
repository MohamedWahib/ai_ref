# -*- coding: utf-8 -*-

from odoo import api, fields, models
from odoo.fields import Domain
from odoo.tools.translate import html_translate
# from odoo.addons.http_routing.models.ir_http import slug   <- REMOVE this import


class WebsiteCaseStudy(models.Model):
    # Pattern: website_portfolio.py / website_service.py — same mixin stack and _inherits
    _name = 'website.case.study'
    _inherits = {'ir.ui.view': 'view_id'}
    _inherit = [
        'mail.thread',
        'mail.activity.mixin',
        'image.mixin',
        'website.seo.metadata',
        'website.published.multi.mixin',
        'website.cover_properties.mixin',
        'website.searchable.mixin',
    ]
    _description = 'Case Study'
    _order = 'sequence, id'
    _rec_name = 'name'

    name = fields.Char(
        string='Client Name',
        required=True,
        translate=True,
        tracking=True,
        help="Name of the client or company (e.g. Academy of Learning)",
    )
    sequence = fields.Integer(
        string='Display Order',
        default=10,
        help="Display order in the case study list page.",
    )

    # --- Theme integration (from website_portfolio.py) ---
    view_id = fields.Many2one(
        'ir.ui.view',
        string='View',
        required=True,
        ondelete='cascade',
    )
    theme_template_id = fields.Many2one(
        'theme.website.case.study',
        string='Theme Template',
        copy=False,
        readonly=True,
    )
    website_id = fields.Many2one(
        'website',
        related='view_id.website_id',
        store=True,
        readonly=False,
        ondelete='cascade',
    )
    arch = fields.Text(
        related='view_id.arch',
        readonly=False,
        depends_context=('website_id',),
    )

    # --- Image design: hero logo section ---
    logo = fields.Image(
        string='Client Logo',
        help="Client/company logo displayed in the hero section of the detail page.",
    )

    # --- Image design: list card description ---
    description = fields.Text(
        string='Short Description',
        translate=True,
        help="Brief description shown on the case study card in the list page.",
    )

    # --- Image design: structured content sections ---
    overview = fields.Html(
        string='Overview',
        translate=html_translate,
        sanitize_attributes=False,
        help="Overview section describing the client and context.",
    )
    challenge = fields.Html(
        string='Challenge',
        translate=html_translate,
        sanitize_attributes=False,
        help="The problem or challenge the client faced.",
    )
    solution = fields.Html(
        string='Solution',
        translate=html_translate,
        sanitize_attributes=False,
        help="The solution provided (supports bullet lists).",
    )
    implementation = fields.Html(
        string='Implementation',
        translate=html_translate,
        sanitize_attributes=False,
        help="How the solution was implemented.",
    )
    results = fields.Html(
        string='Results',
        translate=html_translate,
        sanitize_attributes=False,
        help="Outcomes and results achieved (supports checkmark items).",
    )

    # --- Image design: highlight cards (Smarter, Faster, Reliable, Empowered) ---
    highlight_ids = fields.One2many(
        'case.study.highlight',
        'case_study_id',
        string='Highlights',
        help="Feature highlight cards displayed below the logo section.",
    )

    # -------------------------------------------------------------------------
    # CRUD overrides (from website_portfolio.py)
    # -------------------------------------------------------------------------

    @api.model_create_multi
    def create(self, vals_list):
        """Auto-create an ir.ui.view when no view_id is provided."""
        for vals in vals_list:
            if 'view_id' not in vals:
                arch = vals.pop('arch', False) or '<div></div>'
                view_vals = {
                    'name': vals.get('name', 'Case Study View'),
                    'type': 'qweb',
                    'arch': arch,
                    'key': 'website_case_study.view_%s'
                           % (vals.get('name', '').lower().replace(' ', '_').replace('-', '_')),
                    'website_id': vals.get(
                        'website_id',
                        self.env['website'].get_current_website().id
                        if self.env.context.get('website_id') else False
                    ),
                }
                view = self.env['ir.ui.view'].create(view_vals)
                vals['view_id'] = view.id
        return super().create(vals_list)

    def unlink(self):
        """Clean up orphan views on deletion (from website_portfolio.py)."""
        views_to_delete = self.view_id.filtered(
            lambda v: not v.inherit_children_ids
        )
        views_to_delete.unlink()
        return super().unlink()

    # -------------------------------------------------------------------------
    # Website URL (from website_portfolio.py)
    # -------------------------------------------------------------------------

    @api.depends('name')
    def _compute_website_url(self):
        super()._compute_website_url()
        for rec in self:
            rec.website_url = (
                "/case-study/%s" % self.env['ir.http']._slug(rec) if rec.id else "#"
            )

    def open_website_url(self):
        return self.env['website'].get_client_action(self.website_url)

    # -------------------------------------------------------------------------
    # Multi-website filtering (from website_portfolio.py)
    # -------------------------------------------------------------------------

    @api.model
    def _search(self, domain, offset=0, limit=None, order=None, **kwargs):
        website_id = self.env.context.get('website_id')
        if not website_id:
            try:
                website = self.env['website'].get_current_website()
                website_id = website.id if website else False
            except Exception:
                website_id = False
                
        if website_id:
            website = self.env['website'].browse(website_id)
            website_domain = website.website_domain()
            domain = Domain(domain) & Domain(website_domain)
            
        return super()._search(
            domain, offset=offset, limit=limit,
            order=order, **kwargs
        )

    # -------------------------------------------------------------------------
    # Website search integration (from website_portfolio.py)
    # -------------------------------------------------------------------------

    @api.model
    def _search_get_detail(self, website, order, options):
        with_description = options.get('displayDescription', True)
        search_fields = ['name']
        fetch_fields = ['id', 'name']
        mapping = {
            'name': {'name': 'name', 'type': 'text', 'match': True},
            'website_url': {'name': 'url', 'type': 'text', 'truncate': False},
        }
        if with_description:
            search_fields.append('description')
            fetch_fields.append('description')
            mapping['description'] = {
                'name': 'description', 'type': 'text', 'match': True,
            }
        return {
            'model': 'website.case.study',
            'base_domain': [],
            'search_fields': search_fields,
            'fetch_fields': fetch_fields,
            'mapping': mapping,
            'icon': 'fa-briefcase',
            'order': 'name desc, id desc' if 'name desc' in order else 'name asc, id desc',
        }

    def _search_render_results(self, fetch_fields, mapping, icon, limit):
        results_data = super()._search_render_results(fetch_fields, mapping, icon, limit)
        for data in results_data:
            data['url'] = '/case-study/%s' % self.env['ir.http']._slug(self.browse(data['id']))
        return results_data

    # -------------------------------------------------------------------------
    # SEO metadata (from website_portfolio.py)
    # -------------------------------------------------------------------------

    def _default_website_meta(self):
        res = super()._default_website_meta()
        res['default_opengraph']['og:description'] = \
            res['default_twitter']['twitter:description'] = self.description
        res['default_opengraph']['og:type'] = 'article'
        res['default_opengraph']['og:title'] = \
            res['default_twitter']['twitter:title'] = self.name
        res['default_opengraph']['og:image'] = \
            res['default_twitter']['twitter:image'] = \
            self.env['website'].image_url(self, 'image_1920')
        return res
