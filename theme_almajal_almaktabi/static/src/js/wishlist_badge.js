/** @odoo-module **/

import { rpc } from '@web/core/network/rpc';
import { registry } from '@web/core/registry';
import { redirect } from '@web/core/utils/urls';
import { Interaction } from '@web/public/interaction';
import wishlistUtils from '@website_sale_wishlist/js/website_sale_wishlist_utils';

/**
 * Extend the existing ProductWishlist Interaction for Odoo 19:
 * - Custom empty state on wishlist page (instead of redirect)
 * - Hide card immediately on removal (visual feedback)
 */
export class ProductWishlistAlMajal extends Interaction {
    static selector = '.wishlist-section';
    
    dynamicContent = {
        '.o_wish_rm': { 't-on-click': this.removeProduct },
        '.o_wish_add': { 't-on-click': this.addToCart },
    };

    /**
     * Remove a product from the wishlist.
     * @param {Event} ev
     */
    async removeProduct(ev) {
        await this._removeProduct(ev.currentTarget);
    }

    /**
     * Add a product to the cart from the wishlist page.
     * @param {Event} ev
     */
    async addToCart(ev) {
        const button = ev.currentTarget;
        const productId = parseInt(button.dataset.productProductId);
        const productTemplateId = parseInt(button.dataset.productTemplateId);
        const isCombo = button.dataset.productType === 'combo';
        const ptavs = JSON.parse(button.dataset.ptavIds || '[]');
        const showQuantity = Boolean(button.dataset.showQuantity);

        const quantity = await this.waitFor(this.services['cart'].add({
            productTemplateId: productTemplateId,
            productId: productId,
            isCombo: isCombo,
            ptavs: ptavs,
        }, {
            isConfigured: false,
            redirectToCart: false,
            showQuantity: showQuantity,
        }));

        if (quantity > 0) {
            // Stay on wishlist page, don't redirect to cart
            await this._removeProduct(button, null);
        }
    }

    /**
     * Remove a product from the wishlist.
     * Custom behavior: show empty state instead of redirecting.
     *
     * @param {Element} button The button that triggered the removal.
     * @param {String|null} emptyRedirectUrl The URL to redirect to if empty (null = stay).
     */
    async _removeProduct(button, emptyRedirectUrl) {
        const article = button.closest('article.o_wishlist_item');
        const wish = article.dataset.wishId;
        const productId = parseInt(article.dataset.productId);

        // Hide the card immediately (instant visual feedback)
        article.style.setProperty('display', 'none', 'important');

        // Call the RPC to remove from server
        await this.waitFor(rpc(`/shop/wishlist/remove/${wish}`));

        // Update wishlist state using standard Odoo 19 utils
        wishlistUtils.removeWishlistProduct(productId);
        wishlistUtils.updateWishlistView();
        wishlistUtils.updateWishlistNavBar();

        // Check if wishlist is now empty
        if (!wishlistUtils.getWishlistProductIds().length) {
            const $section = this.el.closest('.wishlist-section') || this.el;
            const emptyMessage = $section.querySelector('#empty-wishlist-message');
            const wishlistTable = $section.querySelector('.o_wishlist_table');
            
            if (emptyMessage) {
                // Show empty state instead of redirecting
                emptyMessage.classList.remove('d-none');
            }
            if (wishlistTable) {
                wishlistTable.classList.add('d-none');
            }
            
            // Fallback redirect only if not on wishlist page and URL provided
            if (!emptyMessage && emptyRedirectUrl) {
                redirect(emptyRedirectUrl);
            }
        }
    }
}

// Register the extended interaction (overrides the standard one)
registry
    .category('public.interactions')
    .add('website_sale_wishlist.product_wishlist', ProductWishlistAlMajal, { force: true });