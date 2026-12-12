/** @odoo-module **/

import publicWidget from "@web/legacy/js/public/public_widget";
import { session } from "@web/session";

publicWidget.registry.AlmajalPasswordToggle = publicWidget.Widget.extend({
    selector: '.almajal_password_field',
    disabledInEditableMode: false,
    events: {
        'click .almajal_password_toggle': '_onTogglePassword',
    },

    _onTogglePassword: function (ev) {
        ev.preventDefault();
        ev.stopPropagation();

        var $input = this.$('input[type="password"], input[type="text"]').first();
        var $eyeIcon = this.$('.almajal_eye_icon');
        var $eyeOffIcon = this.$('.almajal_eye_off_icon');

        if ($input.attr('type') === 'password') {
            $input.attr('type', 'text');
            $eyeIcon.addClass('d-none');
            $eyeOffIcon.removeClass('d-none');
        } else {
            $input.attr('type', 'password');
            $eyeIcon.removeClass('d-none');
            $eyeOffIcon.addClass('d-none');
        }
    },
});

publicWidget.registry.AlmajalPhoneCountryCode = publicWidget.Widget.extend({
    selector: '.field-phone',
    disabledInEditableMode: false,

    start: function () {
        var self = this;
        return this._super.apply(this, arguments).then(function () {
            var telField = self.el.querySelector('input[type="tel"]');
            if (telField && session.geoip_phone_code) {
                var val = telField.value.trim();
                if (!val || /^\+\d{1,4}$/.test(val)) {
                    telField.value = '+' + session.geoip_phone_code;
                }
            }
        });
    },
});
