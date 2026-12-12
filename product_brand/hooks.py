# -*- coding: utf-8 -*-
"""
Migration hooks for product_brand.
Cleans up stale ir.ui.view records that used old Odoo 16/17 xpaths
(e.g. //form[contains(@class,'js_attributes')]) which no longer exist
in Odoo 19's website_sale templates.
"""


def _delete_stale_views(env):
    """Delete stale product_brand views with old js_attributes xpath."""
    env.cr.execute("""
        DELETE FROM ir_model_data d
        USING ir_ui_view v
        WHERE d.model = 'ir.ui.view'
          AND d.res_id = v.id
          AND d.module = 'product_brand'
          AND d.name IN ('brand_sidebar_filter', 'brand_bar')
          AND v.arch_db::text LIKE '%js_attributes%'
    """)
    env.cr.execute("""
        DELETE FROM ir_ui_view
        WHERE key IN (
            'product_brand.brand_sidebar_filter',
            'product_brand.brand_bar'
        )
          AND arch_db::text LIKE '%js_attributes%'
    """)


def pre_init_hook(env):
    """Delete stale views before module data is loaded (install)."""
    _delete_stale_views(env)


def pre_migrate(env, version):
    """Delete stale views BEFORE module data is loaded on upgrade.
    
    This fires before XML data files are parsed, so it removes stale
    ir.ui.view records with old xpaths (e.g. js_attributes) that would
    cause ParseError during data loading.
    """
    if version:  # Only on upgrade, not fresh install
        _delete_stale_views(env)


def post_migrate(env, version):
    """Delete stale views after each upgrade as well (safety net)."""
    _delete_stale_views(env)
