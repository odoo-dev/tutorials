{
    "name": "estate",
    "version": "20.0.1.0.0",
    "summary": "An importable estate module",
    "author": "Odoo S.A.",
    "website": "https://www.odoo.com",
    "license": "LGPL-3",
    "depends": [
        "base",
        "base_import_module",
    ],
    "data": [
        "models/estate_property_type.xml",
        "models/estate_property_tag.xml",
        "models/estate_property_offer.xml",
        "models/estate_property.xml",
        "security/ir.access.csv",
        "views/estate_property_views.xml",
        "views/estate_property_type_views.xml",
        "views/estate_property_tag_views.xml",
        "views/estate_property_offer_views.xml",
        "views/estate_menus.xml",
    ],
}
