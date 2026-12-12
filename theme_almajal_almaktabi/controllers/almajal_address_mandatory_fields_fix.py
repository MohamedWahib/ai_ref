# Part of AlMajal customizations.

from odoo.addons.portal.controllers.portal import CustomerPortal


class AlmajalCustomerPortalAddress(CustomerPortal):
    """Remove street/city/zip/country/state from the server-side mandatory
    address fields.

    These fields are permanently hidden in the portal address form
    (see `portal_my_details_fields_custom`), so they must never block
    submission with "Some required fields are empty." — regardless of the
    selected country's address format (state_required / zip_required).

    We only need name/email(/phone) to stay mandatory, which are already
    covered by the base `{'name', 'email'}` + 'phone' in
    `_get_mandatory_billing_address_fields` / `_get_mandatory_delivery_address_fields`.
    """

    def _get_mandatory_address_fields(self, country_sudo):
        # Intentionally return an empty set: we don't collect/require
        # street, city, zip, country or state on this portal.
        return set()