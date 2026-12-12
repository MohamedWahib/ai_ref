# -*- coding: utf-8 -*-
"""
Theme mirror models for Case Study.
Pattern: website_portfolio/models/theme_models.py
"""

from odoo import fields, models
from odoo.tools.translate import html_translate


class ThemeWebsiteCaseStudy(models.Model):
    """Theme template model for website.case.study.
    Based on theme.website.page pattern (core Odoo theme_models.py).
    """
    _name = 'theme.website.case.study'
    _description = 'Theme Case Study'
    _inherit = ['image.mixin']

    name = fields.Char(string='Name', required=True, translate=True)
    logo = fields.Image(string='Client Logo')

    view_id = fields.Many2one(
        'theme.ir.ui.view',
        string='View',
        required=True,
        ondelete='cascade',
    )
    copy_ids = fields.One2many(
        'website.case.study',
        'theme_template_id',
        string='Case Studies using this template',
        copy=False,
        readonly=True,
    )

    sequence = fields.Integer(string='Sequence', default=10)
    description = fields.Text(string='Short Description', translate=True)
    overview = fields.Html(string='Overview', translate=html_translate, sanitize_attributes=False)
    challenge = fields.Html(string='Challenge', translate=html_translate, sanitize_attributes=False)
    solution = fields.Html(string='Solution', translate=html_translate, sanitize_attributes=False)
    implementation = fields.Html(string='Implementation', translate=html_translate, sanitize_attributes=False)
    results = fields.Html(string='Results', translate=html_translate, sanitize_attributes=False)
    is_published = fields.Boolean(string='Is Published', default=True)

    def _convert_to_base_model(self, website, **kwargs):
        """Convert theme template to actual website.case.study record.
        Pattern: theme.website.portfolio._convert_to_base_model
        """
        self.ensure_one()
        view_id = self.view_id.copy_ids.filtered(lambda x: x.website_id == website)
        if not view_id:
            return False

        new_rec = {
            'name': self.name,
            'view_id': view_id.id,
            'theme_template_id': self.id,
        }
        for field_name in [
            'image_1920', 'logo', 'sequence', 'description',
            'overview', 'challenge', 'solution', 'implementation', 'results',
        ]:
            if hasattr(self, field_name):
                new_rec[field_name] = getattr(self, field_name)
        if hasattr(self, 'is_published'):
            new_rec['is_published'] = self.is_published
        return new_rec


class ThemeCaseStudyHighlight(models.Model):
    """Theme template model for case.study.highlight."""
    _name = 'theme.case.study.highlight'
    _description = 'Theme Case Study Highlight'
    _order = 'sequence, id'

    name = fields.Char(string='Title', required=True, translate=True)
    description = fields.Text(string='Description', translate=True)
    icon = fields.Image(string='Icon')
    sequence = fields.Integer(string='Sequence', default=10)
    case_study_id = fields.Many2one(
        'theme.website.case.study',
        string='Theme Case Study',
        required=True,
        ondelete='cascade',
    )
    copy_ids = fields.One2many(
        'case.study.highlight',
        'theme_template_id',
        string='Highlights using this template',
        copy=False,
        readonly=True,
    )

    def _convert_to_base_model(self, website, **kwargs):
        self.ensure_one()
        # Find the actual website.case.study created from the parent theme record
        actual_cs = self.case_study_id.copy_ids.filtered(
            lambda r: r.website_id == website
        )
        if not actual_cs:
            return False
        return {
            'name': self.name,
            'description': self.description,
            'icon': self.icon,
            'sequence': self.sequence,
            'case_study_id': actual_cs[0].id,
            # website_id is mandatory: core _update_records matches existing
            # copies with copy_ids.filtered(lambda m: m.website_id == website);
            # without it every theme upgrade creates a duplicate set.
            'website_id': website.id,
            # key (the template xmlid, 'theme_xxx.yyy') lets core _theme_cleanup
            # garbage-collect copies whose template was removed from the theme.
            'key': self.get_external_id().get(self.id) or False,
            'theme_template_id': self.id,
        }


class IrUiView(models.Model):
    _inherit = 'ir.ui.view'

    case_study_ids = fields.One2many(
        'website.case.study',
        'view_id',
        string='Case Studies using this view',
        readonly=True,
    )
