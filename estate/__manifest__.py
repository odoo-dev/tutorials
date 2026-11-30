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
        'security/ir.access.csv',

        'models/estate_property.xml',
    ],
}