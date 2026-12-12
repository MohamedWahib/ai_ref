# -*- coding: utf-8 -*-

from odoo import fields, models


class CaseStudyHighlight(models.Model):
    """
    Repeatable highlight cards shown on the case study detail page.
    Image design: 4 icon cards in a row (Smarter, Faster, Reliable, Empowered).
    Pattern: portfolio_image.py — simple child model with sequence ordering.
    """
    _name = 'case.study.highlight'
    _description = 'Case Study Highlight'
    _order = 'sequence, id'
    
    key = fields.Char()
    website_id = fields.Many2one('website', string='Website')
    active = fields.Boolean(default=True)

    name = fields.Char(
        string='Title',
        required=True,
        translate=True,
        help="Highlight label (e.g. Smarter, Faster, Reliable, Empowered).",
    )
    description = fields.Text(
        string='Description',
        translate=True,
        help="Short description text under the highlight title.",
    )
    icon = fields.Image(
        string='Icon',
        help="SVG or PNG icon displayed in the highlight circle.",
    )
    sequence = fields.Integer(string='Sequence', default=10)
    case_study_id = fields.Many2one(
        'website.case.study',
        string='Case Study',
        index=True,
        ondelete='cascade',
    )
    theme_template_id = fields.Many2one(
        'theme.case.study.highlight',
        string='Theme Template',
        copy=False,
        readonly=True,
    )
