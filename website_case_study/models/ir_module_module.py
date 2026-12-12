# -*- coding: utf-8 -*-
"""
Extension of ir.module.module for theme support.
Pattern: website_portfolio/models/ir_module_module.py
"""

from collections import OrderedDict
from odoo import models


class IrModuleModule(models.Model):
    _inherit = 'ir.module.module'

    @property
    def _theme_model_names(self):
        parent_models = super()._theme_model_names if hasattr(super(), '_theme_model_names') else OrderedDict()
        models = OrderedDict(parent_models)
        models.update([
            ('website.case.study', 'theme.website.case.study'),
            ('case.study.highlight', 'theme.case.study.highlight'),
        ])
        return models

    @property
    def _theme_translated_fields(self):
        parent_fields = super()._theme_translated_fields if hasattr(super(), '_theme_translated_fields') else {}
        fields = dict(parent_fields)
        fields['theme.website.case.study'] = [
            ('theme.website.case.study,name', 'website.case.study,name'),
            ('theme.website.case.study,description', 'website.case.study,description'),
            ('theme.website.case.study,overview', 'website.case.study,overview'),
            ('theme.website.case.study,challenge', 'website.case.study,challenge'),
            ('theme.website.case.study,solution', 'website.case.study,solution'),
            ('theme.website.case.study,implementation', 'website.case.study,implementation'),
            ('theme.website.case.study,results', 'website.case.study,results'),
        ]
        fields['theme.case.study.highlight'] = [
            ('theme.case.study.highlight,name', 'case.study.highlight,name'),
            ('theme.case.study.highlight,description', 'case.study.highlight,description'),
        ]
        return fields

    # NOTE: no _theme_load/_update_records override. Registering the models in
    # _theme_model_names is enough: core _theme_load iterates that dict and its
    # generic _update_records handles create/update/cleanup idempotently
    # (matching copies on website_id, see website/models/ir_module_module.py).
    # A previous override here re-processed both models after super(), creating
    # a duplicate highlight set on every theme upgrade.
