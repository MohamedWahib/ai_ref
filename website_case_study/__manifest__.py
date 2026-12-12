# -*- coding: utf-8 -*-
{
    'name': 'Website Case Study',
    'version': '19.0.1.1.0',
    'category': 'Website',
    'summary': 'Manage and display case studies on your website',
    'description': """
        Website Case Study Module
        =========================
        This module allows you to:
        - Create and manage case studies
        - Display case studies on your website with professional layout
        - SEO optimization for case study pages
        - Structured sections: Overview, Challenge, Solution, Implementation, Results
    """,
    'author': 'Mohamed Wahib',
    'support': 'mwhyb133@gmail.com',
    'depends': ['website', 'mail'],
    'data': [
        'security/ir.model.access.csv',
        'security/website_case_study_security.xml',
        'views/website_case_study_views.xml',
        'views/website_case_study_menu.xml',
        'views/case_study_templates.xml',
    ],
    'assets': {
        'web.assets_frontend': [
            'website_case_study/static/src/scss/case_study.scss',
        ],
    },
    'license': 'LGPL-3',
    'installable': True,
    'application': False,
    'auto_install': False,
}
