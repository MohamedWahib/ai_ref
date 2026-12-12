/** @odoo-module **/

import publicWidget from "@web/legacy/js/public/public_widget";
import { loadJS } from "@web/core/assets";

publicWidget.registry.ShopBannerSwiper = publicWidget.Widget.extend({
    selector: '.shopBannerSwiper',
    disabledInEditable: true,

    start: function () {
        var self = this;
        var superDef = this._super.apply(this, arguments);

        if (document.body.classList.contains("editor_enable")) {
            return superDef;
        }

        return Promise.all([
            superDef,
            loadJS('/product_brand/static/src/js/swiper/swiper-bundle.min.js'),
        ]).then(function () {
            self.swiper = new Swiper(self.el, {
                loop: true,
                initialSlide: 0,
                autoplay: {
                    delay: 5000,
                    disableOnInteraction: false,
                },
                speed: 800,
                spaceBetween: 0,
                grabCursor: true,
                pagination: {
                    el: '.swiper-pagination',
                    clickable: true,
                },
                navigation: {
                    nextEl: '.swiper-button-next',
                    prevEl: '.swiper-button-prev',
                },
            });
        });
    },

    destroy: function () {
        if (this.swiper) {
            this.swiper.destroy(true, true);
            this.swiper = undefined;
        }
        this._super.apply(this, arguments);
    },
});