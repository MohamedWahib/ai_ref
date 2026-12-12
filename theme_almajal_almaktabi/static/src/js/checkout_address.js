/** @odoo-module **/

/**
 * Checkout address cards — visual selection fix.
 *
 * Odoo's built-in handler (_onClickChangeAddress) fires during the BUBBLE phase
 * on .oe_website_sale and removes js_change_billing/js_change_shipping from the
 * clicked card, then adds bg-primary border border-primary.
 *
 * We use CAPTURE phase so our listener fires FIRST (before Odoo removes the
 * class). We record the section, then defer the class swap until after Odoo's
 * synchronous handler has run.
 */
document.addEventListener("click", function (ev) {
    const card = ev.target.closest(".js_change_billing, .js_change_shipping");
    if (!card) return;

    const section = card.closest(".all_billing, .all_shipping");
    if (!section) return;

    // Defer to run after Odoo's synchronous handler has modified classes
    setTimeout(function () {
        // Odoo added bg-primary to the newly selected card
        const newCard = section.querySelector(".card.bg-primary");
        if (newCard) {
            newCard.classList.remove("bg-primary", "border-primary", "border");
            newCard.classList.add("o-address-selected");
        }

        // Remove o-address-selected from the previously selected card
        section.querySelectorAll(".o-address-selected").forEach(function (c) {
            if (c !== newCard) {
                c.classList.remove("o-address-selected");
                const jsClass = section.classList.contains("all_billing")
                    ? "js_change_billing"
                    : "js_change_shipping";
                c.classList.add(jsClass);
            }
        });
    }, 0);
}, true); // capture=true: fires before Odoo's bubble handler removes js_change_billing

/**
 * Checkout address section reorder + "Use same address for billing" toggle.
 *
 * Runs after DOM is ready:
 * 1. Moves Delivery section before Billing section (DOM reorder via JS).
 * 2. Inserts a Bootstrap toggle switch between the two sections.
 * 3. Reads the server-rendered `same_shipping` flag to pre-check the toggle
 *    and hide billing when billing === shipping on initial load.
 * 4. On toggle check: syncs billing selection to the selected delivery address
 *    (fires Odoo's AJAX handler) and hides the billing section.
 * 5. On toggle uncheck: shows billing section.
 */
(function initCheckoutReorder() {
    // Odoo's bundle loads AFTER DOMContentLoaded has already fired.
    // Use readyState check: run immediately if DOM ready, otherwise wait.
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initCheckoutReorder);
        return;
    }

    var billingWrap  = document.querySelector('.o-billing-section-wrap');
    var allBilling   = document.querySelector('.all_billing');
    var shippingWrap = document.querySelector('.o-shipping-section-wrap');
    var allShipping  = document.querySelector('.all_shipping');

    // Only active on the checkout address page
    if (!billingWrap || !allBilling || !shippingWrap || !allShipping) return;

    var parent = billingWrap.parentNode;

    // 1. Reorder: move shipping (header + address list) before billing
    parent.insertBefore(shippingWrap, billingWrap);
    parent.insertBefore(allShipping,  billingWrap);

    // 2. Insert toggle between shipping section and billing section
    var toggleEl = document.createElement('div');
    toggleEl.className = 'o-same-address-toggle my-3';
    toggleEl.innerHTML =
        '<div class="form-check form-switch mb-0">' +
        '<input class="form-check-input" type="checkbox" id="o-same-billing-check" />' +
        '<label class="form-check-label" for="o-same-billing-check">' +
        'Use same address for billing</label>' +
        '</div>';
    parent.insertBefore(toggleEl, billingWrap);

    // Helpers — use d-none (display:none !important) to beat Bootstrap's d-flex !important
    function showBilling() {
        billingWrap.classList.remove('d-none');
        allBilling.classList.remove('d-none');
    }
    function hideBilling() {
        billingWrap.classList.add('d-none');
        allBilling.classList.add('d-none');
    }

    // Sync billing selection to match currently selected shipping address
    function syncBillingToShipping() {
        var sel = allShipping.querySelector('.o-address-selected');
        if (!sel) return;
        var pid = sel.dataset.partnerId;
        var cards = allBilling.querySelectorAll('.o-address-card');
        for (var i = 0; i < cards.length; i++) {
            if (cards[i].dataset.partnerId === pid &&
                !cards[i].classList.contains('o-address-selected')) {
                cards[i].click(); // triggers Odoo's AJAX update + our visual handler
                break;
            }
        }
    }

    // 3. Initialize from server-rendered flag (same_shipping QWeb variable → data-same)
    var flagEl   = document.getElementById('o-checkout-same-billing-flag');
    var isSame   = flagEl && flagEl.dataset.same === '1';
    var checkbox = document.getElementById('o-same-billing-check');

    if (isSame) {
        checkbox.checked = true;
        hideBilling();
    }

    // 4. Handle toggle changes
    checkbox.addEventListener('change', function () {
        if (this.checked) {
            syncBillingToShipping();
            hideBilling();
        } else {
            showBilling();
        }
    });
}());
