# Part of Yousef Al Sabbah's Odoo addons. MIT licence: see the LICENSE file for full copyright and licensing details.
"""Entries of deferred revenues and deferred expenses (account.move), as in Odoo 16.

A deferred revenue recognises a credit: its entries move the amount from the Deferred Revenue Account (debit) to the
Revenue Account (credit), so the amounts the asset engine computes are inverted for it, in the same places Odoo 16
inverted them. A deferred expense or revenue is closed as soon as all its entries are posted.
"""

from odoo import _, api, fields, models


class AccountMove(models.Model):
    """Journal entries, among them the recognition entries of deferred expenses and revenues."""

    _inherit = "account.move"

    linked_asset_type = fields.Char(
        compute="_compute_asset_ids",
        help="Kind of the records this entry created, for the label of its button (Odoo 16).",
    )

    @api.model
    def _prepare_move_for_asset_depreciation(self, vals):
        """
        Build a recognition entry; for a deferred revenue, invert the amount, as Odoo 16 did at each caller: on the
        board, on a re-evaluation's catch-up entry and when an entry is reversed, but not on a value decrease.

        :param dict vals: the values the asset engine passes (asset_id, amount, dates)
        :return: the values of the entry
        """
        asset = vals.get("asset_id")
        if asset and asset.asset_type == "sale" and not vals.get("asset_value_change"):
            vals = dict(vals, amount=-vals["amount"])
        return super()._prepare_move_for_asset_depreciation(vals)

    def _get_asset_depreciation_line(self):
        """The recognition line of a deferred revenue is on its Revenue Account (an income account)."""
        if self.asset_id.asset_type == "sale":
            asset = self.asset_id
            return self.line_ids.filtered(
                lambda line: line.account_id.internal_group == "income"
                or line.account_id == asset.account_depreciation_expense_id
            )
        return super()._get_asset_depreciation_line()

    @api.depends("line_ids.balance")
    def _compute_depreciation_value(self):
        """The recognised amount of a deferred revenue is the credit on its Revenue Account, shown positive."""
        super()._compute_depreciation_value()
        for move in self:
            asset = move.asset_id or move.reversed_entry_id.asset_id
            if asset.asset_type == "sale":
                lines = move.line_ids.filtered(
                    lambda line, asset=asset: line.account_id.internal_group == "income"
                    or line.account_id == asset.account_depreciation_expense_id
                )
                move.depreciation_value = -sum(lines.mapped("balance"))

    def _inverse_depreciation_value(self):
        """Changing a deferred revenue's amount debits its Deferred Revenue Account and credits its Revenue Account."""
        revenues = self.filtered(lambda move: move.asset_id.asset_type == "sale")
        for move in revenues:
            amount = abs(move.depreciation_value)
            account = move.asset_id.account_depreciation_id
            move.write(
                {
                    "line_ids": [
                        (1, line.id, {"balance": amount if line.account_id == account else -amount})
                        for line in move.line_ids
                    ]
                }
            )
        super(AccountMove, self - revenues)._inverse_depreciation_value()

    @api.depends("line_ids.asset_ids")
    def _compute_asset_ids(self):
        """Label the buttons of a deferred expense or revenue as Odoo 16: Expense, Revenue, Def. Expenses..."""
        super()._compute_asset_ids()
        for move in self:
            move.linked_asset_type = move.asset_ids[:1].asset_type
            kind = move.asset_id.asset_type
            if kind in ("expense", "sale"):
                move.asset_id_display_name = _("Expense") if kind == "expense" else _("Revenue")

    def message_post(self, **kwargs):
        """On a bill, say "A deferred expense has been created for this move", as Odoo 16 did."""
        kind = self.env.context.get("asset_deferred_kind")
        body = kwargs.get("body")
        prefix = str(_("An asset has been created for this move:"))
        if kind and isinstance(body, str) and str(body).startswith(prefix):
            new = (
                _("A deferred expense has been created for this move:")
                if kind == "expense"
                else _("A deferred revenue has been created for this move:")
            )
            kwargs["body"] = body.replace(prefix, str(new), 1)
        return super().message_post(**kwargs)

    def _post(self, soft=True):
        """Post, then close the deferred expenses and revenues whose entries are all posted."""
        posted = super()._post(soft)
        posted._close_deferred_assets()
        return posted

    def _close_deferred_assets(self):
        """Close each deferred expense or revenue of these entries once all its entries are posted (Odoo 16)."""
        for asset in self.asset_id:
            if asset.asset_type in ("expense", "sale") and all(
                move.state == "posted" for move in asset.depreciation_move_ids
            ):
                asset.write({"state": "close"})


class AccountMoveLine(models.Model):
    """Journal items that can be turned into a deferred expense or revenue."""

    _inherit = "account.move.line"

    def _turn_as_asset(self, asset_type, view_name, view):
        """
        Open a new record of the given kind, made from these journal items (as Odoo 16's _turn_as_asset).

        :raises UserError: if a line is not posted or the lines are on different accounts
        """
        action = self.turn_as_asset()
        action.update(
            {
                "name": view_name,
                "views": [[view.id, "form"]],
            }
        )
        action["context"] = dict(action.get("context") or {}, asset_type=asset_type, default_asset_type=asset_type)
        return action

    def turn_as_deferred(self):
        """Turn debit items into a deferred expense and credit items into a deferred revenue (Odoo 16)."""
        balance = sum(line.debit - line.credit for line in self)
        if balance > 0:
            return self._turn_as_asset(
                "expense",
                self.env._("Turn as a deferred expense"),
                self.env.ref("account_asset_deferred.view_account_asset_expense_form"),
            )
        return self._turn_as_asset(
            "sale",
            self.env._("Turn as a deferred revenue"),
            self.env.ref("account_asset_deferred.view_account_asset_revenue_form"),
        )
