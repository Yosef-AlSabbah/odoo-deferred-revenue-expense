# Part of Yousef Al Sabbah's Odoo addons. MIT licence: see the LICENSE file for full copyright and licensing details.
{
    "name": "Deferred Revenues and Expenses (Odoo 16 Models)",
    "summary": "Deferred Expense Models, Deferred Revenue Models, Deferred Expenses and Deferred Revenues, as in "
    "Odoo 16: each prepaid or deferred revenue account recognised by its own model",
    "version": "19.0.1.0.0",
    "category": "Accounting/Accounting",
    "author": "Sudoo.sh, Yousef Al Sabbah",
    "website": "https://sudoo.sh",
    "support": "support@sudoo.sh",
    "license": "Other OSI approved licence",
    "maintainer": "Sudoo.sh, Yousef Al Sabbah",
    "depends": ["account_asset"],
    "uninstall_hook": "uninstall_hook",
    "data": [
        "views/account_asset_views.xml",
        "views/account_deferred_revenue_views.xml",
        "views/account_deferred_expense_views.xml",
        "views/account_account_views.xml",
        "views/account_move_views.xml",
    ],
    "images": ["static/description/banner.png"],
    "application": False,
    "installable": True,
}
