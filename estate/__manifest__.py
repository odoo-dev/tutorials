{
    "name": "Real Estate",  # module name
    "application": True,  # marks this as application
    "license": "LGPL-3",  # without it errors occur when u run so having it is nice.
    "author": "momed",
    "depends": ["mail"],
    "data": [
        "security/ir.access.csv",
        "views/estate_property_views.xml",
        "views/estate_property_tag_views.xml",
        "views/estate_property_type_views.xml",
        "views/estate_property_offer_views.xml",
        "views/res_users_views.xml",
        "views/estate_menus.xml",
    ],
    "category": 'uncategorized',
    "version": '1.0',
}
