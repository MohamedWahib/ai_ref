/** @odoo-module **/

import publicWidget from "@web/legacy/js/public/public_widget";

publicWidget.registry.SuggestedCarousel = publicWidget.Widget.extend({
    selector: '.o_suggested_carousel',

    start() {
        this._syncWishlistButtons();
        return this._super(...arguments);
    },

    _syncWishlistButtons() {
        const wishlistIds = JSON.parse(
            sessionStorage.getItem('website_sale_wishlist_product_ids') || '[]'
        );
        this.el.querySelectorAll('.o_add_wishlist').forEach((btn) => {
            const productId = parseInt(btn.dataset.productProductId);
            if (wishlistIds.includes(productId)) {
                btn.disabled = true;
                btn.classList.add('disabled');
            }
        });
    },
});