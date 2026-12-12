/** @odoo-module **/

import publicWidget from "@web/legacy/js/public/public_widget";

publicWidget.registry.CategoryAccordionToggle = publicWidget.Widget.extend({
    selector: '.o_shop_collapse_category',
    events: {
        'click .accordion-header .category-toggle': '_onCategoryClick',
    },

    _onCategoryClick(ev) {
        ev.preventDefault();
        ev.stopPropagation();

        const header = ev.currentTarget.closest('.accordion-header');
        if (!header) return;

        const btn = header.querySelector('.accordion-button');
        if (btn) {
            btn.click();
        }
    },
});

publicWidget.registry.HideReviewEmptyImage = publicWidget.Widget.extend({
    selector: '#tab-review',

    start() {
        this._observeReviewAdded();
        return this._super(...arguments);
    },

    _observeReviewAdded() {
        const container = this.el;

        // Observe DOM changes inside review thread
        const observer = new MutationObserver(() => {
            const imgWrapper = container.querySelector(
                'img[src*="nothing.webp"]'
            );

            // If a review is added → remove image
            if (imgWrapper && container.querySelector('.o_portal_chatter_message')) {
                imgWrapper.closest('.text-center')?.remove();
                observer.disconnect();
            }
        });

        observer.observe(container, {
            childList: true,
            subtree: true,
        });
    },
});