# Part of Yousef Al Sabbah's Odoo addons. MIT licence: see the LICENSE file for full copyright and licensing details.
"""Which accounts create deferred revenues and deferred expenses (account.account).

As in Odoo 16, the type of the account decides what a journal item on it creates when the account automates it
(Automation tab): a fixed or non-current asset account creates an asset, a prepaid or current asset account a
deferred expense, a current or non-current liability account a deferred revenue.
"""

from odoo import api, fields, models
from odoo.exceptions import ValidationError

# Account types and what a journal item on them creates, as in Odoo 16 (account_asset, account.py).
ASSET_TYPES_BY_ACCOUNT_TYPE = {
    "asset_fixed": "purchase",
    "asset_non_current": "purchase",
    "asset_prepayments": "expense",
    "asset_current": "expense",
    "liability_current": "sale",
    "liability_non_current": "sale",
}

FORM_VIEWS = {
    "purchase": "account_asset.view_account_asset_form",
    "expense": "account_asset_deferred.view_account_asset_expense_form",
    "sale": "account_asset_deferred.view_account_asset_revenue_form",
}


class AccountAccount(models.Model):
    """An account that can automate assets, deferred expenses or deferred revenues."""

    _inherit = "account.account"

    asset_type = fields.Selection(
        selection=[("sale", "Deferred Revenue"), ("expense", "Deferred Expense"), ("purchase", "Asset")],
        compute="_compute_can_create_asset",
        help="What a journal item on this account creates when the account automates it.",
    )

    @api.depends("account_type")
    def _compute_can_create_asset(self):
        """Allow prepaid and liability accounts to automate deferrals, and open the matching model form."""
        super()._compute_can_create_asset()
        for account in self:
            asset_type = ASSET_TYPES_BY_ACCOUNT_TYPE.get(account.account_type, False)
            account.asset_type = asset_type
            account.can_create_asset = bool(asset_type)
            account.form_view_ref = FORM_VIEWS.get(asset_type, FORM_VIEWS["purchase"])

    @api.constrains("asset_model_ids")
    def _check_one_deferred_model(self):
        """
        A prepaid or deferred revenue account takes one model, as in Odoo 16: with
        several, each bill line would be deferred once per model.

        :raises ValidationError: if such an account has more than one model
        """
        for account in self:
            if account.asset_type in ("expense", "sale") and len(account.asset_model_ids) > 1:
                raise ValidationError(
                    self.env._(
                        "The account %(account)s takes one Deferred Expense or Deferred Revenue Model.",
                        account=account.display_name,
                    )
                )
