from odoo import fields, models


class ArtGalleryArtwork(models.Model):
    _name = "art.gallery.artwork"
    _description = "Art Gallery Artwork"

    title = fields.Char(default="Untitled", required=True)
    artist = fields.Char(default="Unknown Artist", required=True)
    creation_year = fields.Integer()
