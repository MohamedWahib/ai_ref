# -*- coding: utf-8 -*-

from odoo import models, _


class Website(models.Model):
    """Extend website to include case studies in search results.
    Pattern: website_service/models/website.py
    """
    _inherit = 'website'

    def get_suggested_controllers(self):
        suggested_controllers = super().get_suggested_controllers()
        suggested_controllers.append(
            (_('Case Studies'), '/case-study', 'website_case_study')
        )
        return suggested_controllers

    def _search_get_details(self, search_type, order, options):
        result = super()._search_get_details(search_type, order, options)
        if search_type in ['case_studies', 'all']:
            result.append(
                self.env['website.case.study']._search_get_detail(
                    self, order, options
                )
            )
        return result