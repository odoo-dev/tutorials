from odoo import api, fields, models
from odoo.exceptions import ValidationError


class EstatePropertyOffer(models.Model):
    _name = 'estate.property.offer'
    _description = 'Real Estate Property Offer'
    _order = "price desc, id"

    price = fields.Float()
    status = fields.Selection([
        ('accepted', 'Accepted'),
        ('refused', 'Refused'),
    ], copy=False)

    # partner_id is the buyer of the offer
    # property_id is the property being offered
    # property_type_id is the type of the property being offered on
    partner_id = fields.Many2one('res.partner', string="Buyer", required=True)
    property_id = fields.Many2one('estate.property', required=True)
    property_type_id = fields.Many2one('estate.property.type', related='property_id.property_type_id', store=True)

    validity = fields.Integer(default=7)

    date_deadline = fields.Date(compute='_compute_date_deadline', inverse='_inverse_date_deadline', store=True)

    _check_offer_price = models.Constraint(
        'CHECK(price >= 0)',
        'Best price must be greater than or equal to 0.',
    )

    # ---------------------------------Compute and Inverse Methods---------------------------------
    @api.depends('create_date', 'validity')
    def _compute_date_deadline(self):
        for offer in self:
            creation_date = offer.create_date or fields.Datetime.now()
            offer.date_deadline = fields.Date.add(creation_date, days=offer.validity)

    def _inverse_date_deadline(self):
        for offer in self:
            creation_date = offer.create_date or fields.Datetime.now()  # create date can be false if the record is not yet created. In that case, we use the current date and time.
            offer.validity = (offer.date_deadline - fields.Date.to_date(creation_date)).days

    # ---------------------------------CRUD Methods---------------------------------
    # what if two offers are created in one batch are they gonna get validated against each other? this doesn't handle parallel records i guess
    # setting offer received without a condition can overwrite another state on any property. i guess its not ready for production and i can't figure a fix nw.
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            property_record = self.env["estate.property"].browse(
                vals["property_id"],
            )

            existing_prices = property_record.property_offer_ids.mapped("price")

            if existing_prices and vals["price"] < max(existing_prices):
                raise ValidationError(
                    self.env._("An offer cannot be lower than an existing offer."),
                )

        offers = super().create(vals_list)
        offers.property_id.write({"state": "offer_received"})

        return offers

    # ---------------------------------Action Buttons---------------------------------
    def action_accept_offer(self):
        for offer in self:
            estate_property = offer.property_id
            # Refuse every other offer on this property
            (estate_property.property_offer_ids - offer).write({"status": "refused"})
            offer.status = "accepted"
            estate_property.write({
                "state": "offer_accepted",
                "buyer_id": offer.partner_id.id,   # write() needs the id
                "selling_price": offer.price,
            })
        return True

    def action_refuse_offer(self):
        for offer in self:
            offer.write({"status": "refused"})
            estate_property = offer.property_id
            # Only undo the sale iff this was the accepted buyer's offer
            if estate_property.buyer_id == offer.partner_id:
                estate_property.write({
                    "buyer_id": False,
                    "selling_price": 0,
                    "state": "new",
                })
        return True
