from odoo import models, fields, api

class Website(models.Model):
    _inherit = "website"

    shop_default_banner_ar = fields.Binary(string="Default Shop Banner (Arabic)", attachment=True)
    shop_default_banner_en = fields.Binary(string="Default Shop Banner (English)", attachment=True)


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    shop_default_banner_ar = fields.Binary(string="Default Shop Banner (Arabic)", attachment=True)
    shop_default_banner_en = fields.Binary(string="Default Shop Banner (English)", attachment=True)

    @api.model
    def get_values(self):
        res = super().get_values()
        website = self.env["website"].get_current_website()
        if website:
            res.update({
                "shop_default_banner_ar": website.shop_default_banner_ar,
                "shop_default_banner_en": website.shop_default_banner_en,
            })
        return res

    def set_values(self):
        super().set_values()
        website = self.env["website"].get_current_website()
        if website:
            website.write({
                "shop_default_banner_ar": self.shop_default_banner_ar,
                "shop_default_banner_en": self.shop_default_banner_en,
            })