# -*- coding: utf-8 -*-
import logging

_logger = logging.getLogger(__name__)


def migrate(cr, version):
    """Remove the case.study.highlight copies accumulated by the theme-load
    duplication bug.

    Before 17.0.1.1.0, theme highlight copies were created without website_id,
    so the theme copy loop could never match them and created a fresh set on
    every theme upgrade (twice per upgrade, due to a redundant _theme_load
    override). All theme-generated copies carry theme_template_id; deleting
    them is safe because the next upgrade of theme_almajal_almaktabi re-runs
    _theme_load and recreates exactly one set per website, now stamped with
    website_id and key. Hand-created highlights (theme_template_id NULL) are
    preserved.
    """
    cr.execute(
        "DELETE FROM case_study_highlight WHERE theme_template_id IS NOT NULL"
    )
    _logger.info(
        "website_case_study: removed %s duplicated theme highlight copies "
        "(recreated cleanly on next theme upgrade)", cr.rowcount
    )
