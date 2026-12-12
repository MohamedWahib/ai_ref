/** @odoo-module **/

import publicWidget from "@web/legacy/js/public/public_widget";

/**
 * Hide the "no reviews yet" empty state immediately when a customer
 * submits a new review, without needing to refresh the page.
 *
 * The portal chatter widget renders new messages into #review_thread
 * after a successful RPC. We watch that container for additions and
 * remove the empty-state placeholder as soon as the first message
 * (.o_portal_chatter_message) appears.
 */
publicWidget.registry.HideReviewEmptyState = publicWidget.Widget.extend({
    selector: "#tab-review",

    start() {
        this._emptyState = this.el.querySelector("#no_review_image");
        this._thread = this.el.querySelector("#review_thread");
        if (!this._emptyState || !this._thread) {
            return this._super(...arguments);
        }

        // If a review is already present at load time, hide the empty state.
        if (this._thread.querySelector(".o_portal_chatter_message")) {
            this._hide();
            return this._super(...arguments);
        }

        // Otherwise, watch for new reviews being injected by the chatter.
        this._observer = new MutationObserver(() => {
            if (this._thread.querySelector(".o_portal_chatter_message")) {
                this._hide();
                this._observer.disconnect();
            }
        });
        this._observer.observe(this._thread, { childList: true, subtree: true });

        return this._super(...arguments);
    },

    destroy() {
        if (this._observer) {
            this._observer.disconnect();
        }
        this._super(...arguments);
    },

    _hide() {
        this._emptyState.classList.add("d-none");
    },
});