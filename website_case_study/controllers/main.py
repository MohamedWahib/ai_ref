# -*- coding: utf-8 -*-

from odoo import http
from odoo.http import request
# from odoo.addons.http_routing.models.ir_http import slug


class WebsiteCaseStudyController(http.Controller):

    # --- Image design: list page with 3-column card grid ---
    @http.route(['/case-study'], type='http', auth='public', website=True, sitemap=True)
    def case_study_list(self, **kwargs):
        """Display all published case studies in a grid layout."""
        case_studies = request.env['website.case.study'].search([
            ('is_published', '=', True),
        ])
        values = {
            'case_studies': case_studies,
        }
        return request.render('website_case_study.case_study_list_template', values)

    # --- Pattern: website_portfolio/controllers/main.py — detail route ---
    @http.route(
        ['/case-study/<model("website.case.study"):case_study>'],
        type='http', auth='public', website=True, sitemap=True,
    )
    def case_study_detail(self, case_study, **kwargs):
        """Display individual case study detail page."""
        values = {
            'case_study': case_study,
            'main_object': case_study,
        }
        return request.render('website_case_study.case_study_detail_template', values)
