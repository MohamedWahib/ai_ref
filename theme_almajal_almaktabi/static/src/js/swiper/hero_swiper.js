/** @odoo-module **/

import publicWidget from "@web/legacy/js/public/public_widget";

publicWidget.registry.HeroSwiper = publicWidget.Widget.extend({
    selector: '.heroSwiper',
    disabledInEditable: true,

    start: function () {

        if (document.body.classList.contains("editor_enable")) {
            return this._super.apply(this, arguments);
        }

        this.swiper = new Swiper(this.el, {
            loop: true,

            initialSlide: 0,
            autoHeight: true,

            autoplay: {
                delay: 5000,
                disableOnInteraction: false,
            },

            speed: 800,
            spaceBetween: 20,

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

        return this._super.apply(this, arguments);
    },
    destroy: function () {
        if (this.swiper) {
            this.swiper.destroy(true, true);
            this.swiper = undefined;
        }
        this._super.apply(this, arguments);
    }
});