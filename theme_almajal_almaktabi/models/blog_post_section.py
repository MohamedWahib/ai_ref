# -*- coding: utf-8 -*-

from odoo import models, fields


class BlogPostSection(models.Model):
    _name = 'blog.post.section'
    _description = 'Blog Post Section'
    _order = 'sequence, id'

    name = fields.Char('Title', required=True, translate=True)
    content = fields.Html('Content', sanitize_style=True, translate=True)
    sequence = fields.Integer('Sequence', default=10)
    blog_post_id = fields.Many2one('blog.post', string='Blog Post', required=True, ondelete='cascade')


class BlogPost(models.Model):
    _inherit = 'blog.post'

    section_ids = fields.One2many('blog.post.section', 'blog_post_id', string='Sections')