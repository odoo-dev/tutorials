from datetime import timedelta

from odoo import fields, models,api


class EstateProperty(models.Model):
    #main module information. _name is the technical name of the model. _description is the human-readable name of the model.
    _name = "estate.property" # Dots become _
    _description = "Real Estate Property"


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
    #garden_area = fields.Integer(default=45)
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
    #many2one relations suffix _id is used to indicate that this field is a many2one relation. The string is the label of the field.
    property_type_id = fields.Many2one("estate.property.type", string="Property Type")
    partner_id = fields.Many2one("res.partner", string="Partner")
    buyer_id = fields.Many2one("res.partner", string="Buyer")
    salesperson_id = fields.Many2one("res.users", string="Salesman", default=lambda self: self.env.user) #self env user gets u current user's records.

    #many to many relations suffix _ids is used to indicate that this field is a many2many relation. The string is the label of the field.
    property_tag_ids = fields.Many2many("estate.property.tag", string="Property Tags")

    #One2Many relations suffix _ids is used to indicate that this field is a one2many relation. 
    property_offer_ids = fields.One2many("estate.property.offer", "property_id", string="Offers")
    
    #---------------------------------Computed Fields---------------------------------
    garden_area = fields.Float(string="Garden Area", compute="_compute_garden_area", store=True)
    @api.depends('has_garden', 'living_area')
    def _compute_garden_area(self): #self is a recordset of the model. It can contain multiple records. We can iterate over the recordset to access each record.
        for property in self:
            property.garden_area = property.living_area * 0.3 if property.has_garden else 0


    total_area = fields.Float(string="Total Area", compute="_compute_total_area", store=True)
    @api.depends("living_area", "garden_area")
    def _compute_total_area(self):
        for record in self:
            record.total_area = record.living_area + record.garden_area

    best_price = fields.Float(string="Best Price Offered", compute="_compute_best_price", store=True)
    @api.depends("property_offer_ids.price")
    def _compute_best_price(self):
        for record in self:
            prices = record.property_offer_ids.mapped("price")
            record.best_price = max(prices) if prices else 0.0