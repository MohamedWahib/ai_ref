from odoo import models, fields, api

class Website(models.Model):
    _inherit = 'website'


    slider_ids = fields.One2many(
        'home.slider', 
        'website_id', 
        string='Home Sliders'
    )

    is_almajal_theme_active = fields.Boolean(
        string='Is AlMajal Theme Active',
        compute='_compute_is_almajal_theme_active'
    )

    @api.depends('theme_id')
    def _compute_is_almajal_theme_active(self):
        for website in self:
            website.is_almajal_theme_active = bool(
                website.theme_id and website.theme_id.name == 'theme_almajal_almaktabi'
            )

    def sale_get_order(self, force_create=False, code=None, update_pricelist=False, **kwargs):
        """Compatibility method for Odoo 19: returns the current cart order."""
        if hasattr(self, '_get_and_cache_current_cart'):
            cart = self._get_and_cache_current_cart()
            if not cart and force_create:
                cart = self._create_cart()
            return cart
        return self.env['sale.order']
class HomeSlider(models.Model):
    _name = 'home.slider'
    _description = 'Home Page Slider'
    _order = 'sequence, id'

    name = fields.Char(string='Slide Name', required=True)
    image_ar = fields.Image(string='Arabic Image', max_width=1920, max_height=640)
    image_en = fields.Image(string='English Image', max_width=1920, max_height=640)
    url = fields.Char(string='Link / URL', default='/shop')
    sequence = fields.Integer(string='Sequence', default=10)
    active = fields.Boolean(string='Active', default=True)

    @api.model
    def _default_website_id(self):
        return self.env['website'].get_current_website().id

    website_id = fields.Many2one(
        'website',
        string='Website',
        ondelete='cascade',
        default=_default_website_id,
        help='Leave empty to display on all websites'
    )