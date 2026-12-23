from odoo import fields, models


class EstatePropertyTag(models.Model):
    _name = "estate.property.tag"
    _description = "Real Estate Property Tag"
    _order = "name desc, id"

    name = fields.Char(required=True)
    color = fields.Integer()

    _check_unique_name = models.Constraint(
            'UNIQUE(name)',
            'Name must be unique.',
        )
