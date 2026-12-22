from odoo import api, fields, models
from odoo.exceptions import ValidationError


class EstatePropertyOffer(models.Model):
    _name = 'estate.property.offer'
    _description = 'Real Estate Property Offer'
    _order ="price desc"

    price = fields.Float()
    status = fields.Selection([
        ('accepted', 'Accepted'),
        ('refused', 'Refused'),
    ], copy=False)

    partner_id = fields.Many2one('res.partner', string="Buyer", required=True)
    property_id = fields.Many2one('estate.property', required=True)

    validity = fields.Integer(default=7)
    
    
    date_deadline = fields.Date(compute='_compute_date_deadline', inverse='_inverse_date_deadline', store=True,)


    #---------------------------------Compute and Inverse Methods---------------------------------
    @api.depends('create_date', 'validity')
    def _compute_date_deadline(self):
        for offer in self:
            creation_date = offer.create_date or fields.Datetime.now()
            offer.date_deadline = fields.Date.add(creation_date, days=offer.validity)

    def _inverse_date_deadline(self):
        for offer in self:
            creation_date = offer.create_date or fields.Datetime.now() #create date can be false if the record is not yet created. In that case, we use the current date and time.
            offer.validity = (offer.date_deadline - fields.Date.to_date(creation_date)).days


    #---------------------------------Action Buttons---------------------------------
    def action_accept_offer(self):
        for offer in self:
            estate_property = offer.property_id
            # Refuse every other offer on this property
            (estate_property.property_offer_ids - offer).write({"status": "refused"})
            offer.status = "accepted"
            estate_property.state = "offer_accepted"
            estate_property.buyer_id = offer.partner_id      # the offer's partner is the BUYER
            estate_property.selling_price = offer.price
        return True

    def action_refuse_offer(self):
        for offer in self:
            offer.status = "refused"
            estate_property = offer.property_id
            # Only undo the sale iff this was the accepted buyer's offer
            if estate_property.buyer_id == offer.partner_id:
                estate_property.buyer_id = False
                estate_property.selling_price = 0
                estate_property.state = "new"
        return True