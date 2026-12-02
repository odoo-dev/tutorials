{
    "name": "Art Gallery",
    "version": "20.0.1.0.0",
    "summary": "A practice module. Art gallery manager.",
    "author": "Odoo S.A.",
    "website": "https://www.odoo.com",
    "license": "LGPL-3",
    "depends": ["base"],
    "data": [
        "security/ir.access.csv",
        "views/art_gallery_artwork_views.xml",
        "views/art_gallery_menus.xml",
    ],
    "installable": True,
    "application": False,
}
