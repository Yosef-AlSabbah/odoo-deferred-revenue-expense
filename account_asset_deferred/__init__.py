# Part of Yousef Al Sabbah's Odoo addons. MIT licence: see the LICENSE file for full copyright and licensing details.
"""Deferred Revenues and Expenses (account_asset_deferred): Odoo 16's Deferred Expense Models, Deferred Revenue
Models, Deferred Expenses and Deferred Revenues, brought back on Odoo 17 and later's Assets."""

from . import models
from . import wizard


def uninstall_hook(env):
    """Put Odoo's Asset Models menu back under Configuration > Accounting.

    The module moves that menu (owned by account_asset) into its Management section. Without this hook, removing the
    module would leave the menu with no parent.
    """
    menu = env.ref("account_asset.menu_action_account_asset_model_form", raise_if_not_found=False)
    parent = env.ref("account.account_account_menu", raise_if_not_found=False)
    if menu and parent:
        menu.parent_id = parent
