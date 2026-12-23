from odoo import api, fields, models


class EstatePropertyType(models.Model):
    _name = "estate.property.type"
    _description = "Real Estate Property Type"
    _order = "sequence, name desc, id"

    name = fields.Char(required=True)

    # Relationships area this links the property type to the properties that have that type. The first argument is the name of the related model, the second argument is the name of the field in the related model that links back to this model.
    property_ids = fields.One2many("estate.property", "property_type_id", string="Properties")
    offer_ids = fields.One2many("estate.property.offer", "property_type_id", string="Offers")
    offer_count = fields.Integer(compute="_compute_offer_count")
    sequence = fields.Integer('Sequence', default=1, help="Used to order Lower is better.")

    _check_unique_name = models.Constraint(
            'UNIQUE(name)',
            'Name must be unique.',
        )

    @api.depends("offer_ids")
    def _compute_offer_count(self):
        for property_type in self:
            property_type.offer_count = len(property_type.offer_ids)
