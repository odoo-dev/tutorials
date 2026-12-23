from odoo import fields, models


# this is an extension not classical inheritcance
class ResUsers(models.Model):
    _inherit = "res.users"

    property_ids = fields.One2many("estate.property", "salesperson_id", string="Real Estate Properties", domain=[("state", "in", ("new", "offer_received"))])
