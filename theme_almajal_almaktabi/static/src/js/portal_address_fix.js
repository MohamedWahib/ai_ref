/** @odoo-module **/

import { patch } from "@web/core/utils/patch";
import { CustomerAddress } from "@portal/interactions/address";
// ^ Adjust this import path if your Odoo version keeps the file elsewhere.
// To find it fast, run inside your addons source:
//   grep -rl "class CustomerAddress extends Interaction" addons/portal enterprise 2>/dev/null
// and use that file's module alias (the @portal/... part is defined in its
// own addon's __manifest__.py "assets"/"web._assets_helpers" or via the
// standard Odoo JS module resolution — same folder path under static/src).

// Fields we permanently hide in portal_my_details_fields_custom (address_form_fields
// inherit). They must NEVER be marked required, no matter what
// /my/address/country_info/<id> returns for the selected country.
const ALMAJAL_HIDDEN_ADDRESS_FIELDS = [
    "street",
    "street2",
    "city",
    "zip",
    "country_id",
    "state_id",
];

patch(CustomerAddress.prototype, {
    async _onChangeCountry(init = false) {
        // Run the original logic first (populates states, toggles required
        // fields based on the selected country's address format).
        await super._onChangeCountry(init);

        // Then force our permanently-hidden fields back to not-required,
        // overriding whatever the country_info response just set.
        ALMAJAL_HIDDEN_ADDRESS_FIELDS.forEach((fieldName) => {
            if (this.addressForm[fieldName]) {
                this._markRequired(fieldName, false);
            }
        });
    },
});