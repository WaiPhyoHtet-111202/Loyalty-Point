{
    'name': 'Loyalty Point',
    'version': '18.0',
    'author': 'Wai Phyo Htet',
    'category': 'Point Management',
    'license': 'LGPL-3',
    'depends': ['hr', 'mail', 'report_xlsx', 'base'],
    'data': [
        'security/point_security.xml',
        'security/ir.model.access.csv',
        'reports/member_point_history_report.xml',
        'views/members.xml',
        'views/state_code.xml',
        'views/township_code.xml',
        'views/nrc_type.xml',
        'views/member_card_type.xml',
        'views/member_card_line.xml',
        'views/merchant.xml',
        'views/branch.xml',
        'views/cash_exchange_point_setting.xml',
        'views/reward_point_setting.xml',
        'views/loyalty_point_transaction.xml',
        'views/hr_employee.xml',
        'wizard/confirmation.xml',
        'views/dashboard.xml',
        'views/menu.xml'
    ],
    'images': [
        'static/description/icon.png'
    ],
    'assets': {
        'web.assets_backend': [
            'loyalty_point/static/src/**/*'
        ]
    }

}
