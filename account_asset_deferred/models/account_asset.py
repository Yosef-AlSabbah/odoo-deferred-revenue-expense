# Part of Yousef Al Sabbah's Odoo addons. MIT licence: see the LICENSE file for full copyright and licensing details.
"""Deferred revenues and deferred expenses (account.asset), as in Odoo 16.

Odoo 16 kept three kinds of records in account.asset, told apart by asset_type: assets (purchase), deferred expenses
(expense) and deferred revenues (sale). A deferred expense moves its amount each period from its Deferred Expense
Account (a prepaid account) to its Expense Account; a deferred revenue from its Deferred Revenue Account (a
liability) to its Revenue Account. Odoo 17 removed the two deferred kinds but kept the engine (models, the board of
entries, posting); this file brings the kinds back on that engine, with the same rules as Odoo 16.
"""

from odoo import _, api, fields, models


class AccountAsset(models.Model):
    """An asset, a deferred expense or a deferred revenue, or a model of one of them."""

    _inherit = "account.asset"

    asset_type = fields.Selection(
        selection=[
            ("sale", "Sale: Revenue Recognition"),
            ("purchase", "Purchase: Asset"),
            ("expense", "Deferred Expense"),
        ],
        compute="_compute_asset_type",
        store=True,
        index=True,
        copy=True,
        readonly=False,
        help="Asset: depreciated over its life. Deferred Expense: a prepaid amount recognised as an expense over "
        "time. Revenue Recognition: an amount received in advance recognised as revenue over time.",
    )

    @api.depends("original_move_line_ids")
    def _compute_asset_type(self):
        """
        Take the kind from the context (the menu the record is created from), else from the account of its
        journal items, else Asset.
        """
        for record in self:
            if not record.asset_type and self.env.context.get("asset_type"):
                record.asset_type = self.env.context["asset_type"]
            if not record.asset_type and record.original_move_line_ids:
                record.asset_type = record.original_move_line_ids.account_id[:1].asset_type
            if not record.asset_type:
                record.asset_type = "purchase"

    @api.depends("original_move_line_ids")
    def _compute_related_purchase_value(self):
        """A deferred revenue comes from credit lines: its value is their amount, positive (as in Odoo 16)."""
        super()._compute_related_purchase_value()
        for asset in self.filtered(lambda a: a.asset_type == "sale"):
            asset.related_purchase_value *= -1

    @api.onchange("account_depreciation_id")
    def _onchange_account_depreciation_id(self):
        """A deferred expense or revenue keeps its amount on its deferral account: it is also its asset account."""
        super()._onchange_account_depreciation_id()
        if not self.original_move_line_ids and self.asset_type in ("expense", "sale"):
            # Always change the account since it is not visible in the deferred forms.
            self.account_asset_id = self.account_depreciation_id

    @api.onchange("asset_type")
    def _onchange_type(self):
        """Recognise a deferred revenue monthly by default, as in Odoo 16."""
        if self.state != "model":
            self.method_period = "1" if self.asset_type == "sale" else "12"

    def action_asset_modify(self):
        """
        Open the modification wizard; a deferred expense or revenue can only be re-evaluated (as in Odoo 16).

        :return: the wizard's window action
        """
        action = super().action_asset_modify()
        if self.asset_type in ("expense", "sale"):
            wizard = self.env["asset.modify"].browse(action["res_id"])
            wizard.with_context(asset_type=self.asset_type).modify_action = "modify"
            action["context"] = dict(action.get("context") or {}, asset_type=self.asset_type)
        return action

    def validate(self):
        """
        Confirm; the chatter of a deferred expense or revenue says so, as in Odoo 16 ("Deferred expense created"),
        instead of "Asset created".
        """
        deferred = self.filtered(lambda asset: asset.asset_type in ("expense", "sale"))
        for kind in ("expense", "sale"):
            records = deferred.filtered(lambda asset, kind=kind: asset.asset_type == kind)
            if records:
                super(AccountAsset, records.with_context(asset_deferred_kind=kind)).validate()
        if self - deferred:
            super(AccountAsset, self - deferred).validate()

    def message_post(self, **kwargs):
        """Word Odoo's "Asset created" messages of a deferred expense or revenue as Odoo 16 did."""
        if len(self) == 1 and self.asset_type in ("expense", "sale") and isinstance(kwargs.get("body"), str):
            kwargs["body"] = self._get_deferred_message(kwargs["body"])
        return super().message_post(**kwargs)

    def _get_deferred_message(self, body):
        """
        Return Odoo 16's wording of an asset's chatter message for this deferred expense or revenue.

        :param str body: the message Odoo's Assets app posts
        :return: the same message, with "asset" replaced by "deferred expense" or "deferred revenue"
        """
        expense = self.asset_type == "expense"
        if str(body) == str(_("Asset created")):
            return _("Deferred expense created") if expense else _("Deferred revenue created")
        prefix = str(_("Asset created from invoice: %s", ""))
        if str(body).startswith(prefix):
            kind = _("Deferred expense") if expense else _("Deferred revenue")
            return body.replace(prefix, str(_("%(kind)s created from invoice: %(link)s", kind=kind, link="")), 1)
        return body

    def action_save_model(self):
        """Save as a model of the same kind, in its own form."""
        action = super().action_save_model()
        if self.asset_type in ("expense", "sale"):
            action["views"] = [[self.env.ref(self._get_deferred_form_xmlid(self.asset_type)).id, "form"]]
            action["context"] = dict(
                action.get("context") or {}, asset_type=self.asset_type, default_asset_type=self.asset_type
            )
        return action

    def open_asset(self, view_mode):
        """Open assets, deferred expenses or deferred revenues in their own views and with their own title."""
        action = super().open_asset(view_mode)
        asset_type = self[:1].asset_type
        if asset_type in ("expense", "sale"):
            action["views"] = [
                v for v in self._get_deferred_views(asset_type) if v[1] in action["view_mode"].split(",")
            ]
            action["context"] = dict(action.get("context") or {}, asset_type=asset_type, default_asset_type=asset_type)
            action["name"] = _("Deferred Expense") if asset_type == "expense" else _("Deferred Revenue")
        return action

    @api.model
    def _get_deferred_form_xmlid(self, asset_type):
        """Return the xml id of the form of a deferred expense or revenue."""
        return {
            "expense": "account_asset_deferred.view_account_asset_expense_form",
            "sale": "account_asset_deferred.view_account_asset_revenue_form",
        }[asset_type]

    @api.model
    def _get_deferred_views(self, asset_type):
        """Return the list and form views of a deferred expense or revenue, as (view id, view type)."""
        list_view = {
            "expense": "account_asset_deferred.view_account_asset_expense_tree",
            "sale": "account_asset_deferred.view_account_asset_sale_tree",
        }[asset_type]
        return [
            (self.env.ref(list_view).id, "list"),
            (self.env.ref(self._get_deferred_form_xmlid(asset_type)).id, "form"),
        ]
