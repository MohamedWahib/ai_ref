# -*- coding: utf-8 -*-
{
    'name': 'AlMajal Category Contact',
    'version': '19.0.1.0.0',
    'summary': 'Category-level custom contact actions instead of website sale',
    'description': """
        AlMajal Category Contact
        =========================
        Lets each public product category disable the website sale for its
        products and render a contact button (WhatsApp / phone / custom URL)
        instead of the price and the "Add to Cart" action.

        Surfaces covered:
        - /shop grid product cards
        - home page dynamic product snippets
        - product detail page (/shop/product)
    """,
    'category': 'Website/Website',
    'author': "AlMajal Tech",
    'license': 'LGPL-3',
    'depends': [
        'theme_almajal_almaktabi',
        'website_sale',
        'website_sale_stock',
    ],
    'data': [
        'views/product_public_category_views.xml',
        'views/templates.xml',
    ],
    'assets': {
        'web.assets_frontend': [
            'almajal_category_contact/static/src/scss/contact_button.scss',
        ],
    },
    'installable': True,
    'auto_install': False,
    'application': False,
}