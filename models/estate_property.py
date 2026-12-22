from datetime import timedelta

from odoo import fields, models,api
from odoo.exceptions import UserError, ValidationError
from odoo.tools.float_utils import float_compare, float_is_zero


class EstateProperty(models.Model):
    #main module information. _name is the technical name of the model. _description is the human-readable name of the model.
    _name = "estate.property" # Dots become _
    _description = "Real Estate Property"
    _order ="id asc"

    #Fields are the columns in the database table. The name of the field is the column name. The type of the field is the column type. The string is the column label. The required is whether the column is required or not. The default is the default value of the column. The readonly is whether the column is readonly or not. The copy is whether the column is copied when duplicating a record or not.
    name = fields.Char(required=True, string="Title")
    description = fields.Text(string="Description")
    postcode = fields.Char(string="Postcode")
    
    #using timedelta to set the default value of the date_availability field to 90 days from today. The copy=False means that when duplicating a record, this field will not be copied. This is useful for fields that should have unique values, such as dates or identifiers.
    date_availability = fields.Date(
        copy=False,
        default=lambda self: fields.Date.today() + timedelta(days=90),
    )
    expected_price = fields.Float(required=True) #required fields must be filled in before saving the record. If not, an error will be raised.
    selling_price = fields.Float(readonly=True, copy=False) #readonly fields cannot be edited by the user. They can only be set by the system. Copy=False means that when duplicating a record, this field will not be copied.
    bedrooms = fields.Integer(default = 2) #deafult placeholder value for the field.
    living_area = fields.Integer(string = "Living Area (SQM)") #string is used for label naming
    facades = fields.Integer()
    has_garage = fields.Boolean(string="Has Garage?")
    has_garden = fields.Boolean(string="Has Garden?")
    garden_area = fields.Integer()
    garden_area_computed = fields.Integer(
        string="Computed Garden Area",
        compute="_compute_garden_area_computed",
    )
    garden_orientation = fields.Selection([
        ('north', 'North'),
        ('south', 'South'),
        ('east', 'East'),
        ('west', 'West'),
    ])
    active = fields.Boolean(default=True)
    state = fields.Selection([
        ('new','New'),
        ('offer_received','Offer Received'),
        ('offer_accepted','Offer Accepted'),
        ('sold','Sold'),
        ('canceled','Canceled'),
    ], default='new')
    
    
    #Relatinships area
    #many2ONE relations suffix _id is used to indicate that this field is a many2one relation. The string is the label of the field.
    property_type_id = fields.Many2one("estate.property.type", string="Property Type")
    owner_id = fields.Many2one("res.partner", string="Owner")
    buyer_id = fields.Many2one("res.partner", string="Buyer")
    salesperson_id = fields.Many2one("res.users", string="Salesman", default=lambda self: self.env.user) #self env user gets u current user's records.

    #many to MANY relations suffix _ids is used to indicate that this field is a many2many relation. The string is the label of the field.
    property_tag_ids = fields.Many2many("estate.property.tag", string="Property Tags")
    
    #One2Many relations suffix _ids is used to indicate that this field is a one2MANY relation. Property ID here is called the inverse
    property_offer_ids = fields.One2many("estate.property.offer", "property_id", string="Offers")

    #---------------------------------Onchange Fields---------------------------------
    #the self here is a singleton. thats why we dont need to loop over onchanges.
    @api.onchange("has_garden")
    def _onchange_garden_area(self):
        if self.has_garden:
            self.garden_area = 10
            self.garden_orientation = 'north'
        else:
            self.garden_area = 0
            self.garden_orientation = False


    #---------------------------------Computed Fields---------------------------------
    total_area = fields.Float(string="Total Area", compute="_compute_total_area", store=True)
    @api.depends("living_area", "garden_area")
    def _compute_total_area(self):
        for record in self:
            record.total_area = record.living_area + record.garden_area

    best_price = fields.Float(string="Best Price Offered", compute="_compute_best_price", store=True)
    @api.depends("property_offer_ids.price")
    def _compute_best_price(self):
        for record in self:
            prices = record.property_offer_ids.mapped("price") #MAPPED returns a list of all the prices of the offers for this property. If there are no offers, it returns an empty list.
            record.best_price = max(prices) if prices else 0.0 #WE CHECK IF PRICES ARE EMPTY FIRST BEFORE WE CALL MAX ON IT. 

    @api.depends("has_garden")
    def _compute_garden_area_computed(self):
        for record in self:
            record.garden_area_computed = 10 if record.has_garden else 0

    #---------------------------------Actions---------------------------------
    #actions are not private since we don't use the _ prefix for them that means they have to be usable by anyone.
    #Why do we loop over self in actions? docs says for usability purposes so external RPC or calls shouldn't fail if there is 0 or 2+ recordS? 
    def action_change_status_sold(self):
        for record in self: 
            if record.state == "canceled":
                raise UserError("Canceled properties cannot be sold.")
            record.state = "sold"
        return True
    
    def action_change_status_cancelled(self):
            for record in self:
                if record.state == "sold":
                    raise UserError("Sold properties cannot be canceled.")
                record.state = "canceled"
            return True

    #---------------------------------SQL Constraints---------------------------------
    _check_expected_price = models.Constraint(
        'CHECK(expected_price > 0)',
        'Expected price must be strictly positive.',
    )

    _check_selling_price = models.Constraint(
        'CHECK(selling_price >= 0)',
        'Selling price must be positive.',
    )

    _check_offer_price = models.Constraint(
        'CHECK(best_price >= 0)',
        'Best price must be greater than or equal to 0.',
    )

    #---------------------------------Python Constraints---------------------------------
    @api.constrains("selling_price", "expected_price") #EVERYTHING IS RECALCULATED UPON CHANGE OF ANY OF THESE FIELDS
    def _check_selling_price_expected_price(self): #SELF HERE IS A RECORDSET OF ALL CHANGED RECORDS.
        for record in self:
            if (
                not float_is_zero(record.selling_price, precision_digits=2)
                and float_compare(
                    record.selling_price,
                    record.expected_price * 0.9,
                    precision_digits=2, #THIS LINE MEANS 2 DECIMAL PLACES PRECISION
                ) < 0
            ):
                raise ValidationError("Selling price cannot be lower than 90% of the expected price.")
            
