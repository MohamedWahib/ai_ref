/** @odoo-module **/

import publicWidget from "@web/legacy/js/public/public_widget";

publicWidget.registry.AlmajalCounter = publicWidget.Widget.extend({
    selector: '.s_ag_glance, .s_almajal_counter',

    start() {
        this._super(...arguments);
        if (document.body.classList.contains('editor_enable')) return;

        this.counters = this.el.querySelectorAll('.s_ag_stat_number, .about-stat-number');
        if (!this.counters.length) return;

        // Capture targets up front so re-runs always count from 0 → target
        this._targets = Array.from(this.counters).map((el) => {
            const text = el.textContent.trim();
            const prefix = text.match(/^[^0-9]*/)[0];
            const target = parseInt(text.replace(/[^0-9]/g, ''), 10);
            return { el, prefix, target, originalText: text };
        });

        this._observer = new IntersectionObserver((entries) => {
            for (const entry of entries) {
                if (entry.isIntersecting) {
                    this._animateAll();
                    this._observer.disconnect();
                    break;
                }
            }
        }, { threshold: 0.2 });

        this._observer.observe(this.el);
    },

    destroy() {
        if (this._observer) this._observer.disconnect();
        this._super(...arguments);
    },

    _animateAll() {
        this._targets.forEach(({ el, prefix, target }) => {
            if (isNaN(target)) return;
            this._animateCounter(el, prefix, target);
        });
    },

    _animateCounter(el, prefix, target) {
        const duration = 1500;
        const start = performance.now();
        const step = (now) => {
            const progress = Math.min((now - start) / duration, 1);
            const ease = 1 - Math.pow(1 - progress, 3);
            const current = Math.round(ease * target);
            el.textContent = prefix + current;
            if (progress < 1) {
                requestAnimationFrame(step);
            } else {
                el.textContent = prefix + target;
            }
        };
        el.textContent = prefix + '0';
        requestAnimationFrame(step);
    },
});
