{
    'name': 'Estate',
    'summary': 'Real estate module',
    'application': True,
    'installable': True,
    'author': 'Thing-odoo',
    'license': 'LGPL-3',
    'depends': [
        'base'
    ],
    'data': [
        'models/estate_property_type.xml',
        'models/estate_property_tag.xml',
        'models/estate_property.xml',
        'models/estate_property_offer.xml',
        'models/estate_property_o2m_link.xml',
        'models/estate_property_actions.xml',

        'security/ir.access.csv',

        'views/estate_property_type_views.xml',
        'views/estate_property_tag_views.xml',
        'views/estate_property_views.xml',
        'views/estate_property_offer_views.xml',
        'views/estate_menu_views.xml',
    ],
}
