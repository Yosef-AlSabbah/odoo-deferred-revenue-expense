# Part of Yousef Al Sabbah's Odoo addons. MIT licence: see the LICENSE file for full copyright and licensing details.
"""Keep deferred expenses and revenues out of the Depreciation Schedule, as Odoo 16 did (assets only)."""

from odoo import models


class AssetsReportCustomHandler(models.AbstractModel):
    """The Depreciation Schedule report."""

    _inherit = "account.asset.report.handler"

    def _query_values(self, options, prefix_to_match=None, forced_account_id=None):
        """
        Return the report's rows for assets only.

        :return: the rows of the report, without deferred expenses and revenues
        """
        rows = super()._query_values(options, prefix_to_match=prefix_to_match, forced_account_id=forced_account_id)
        deferred_ids = set(
            self.env["account.asset"]
            .with_context(active_test=False)
            .search([("id", "in", [row["asset_id"] for row in rows]), ("asset_type", "in", ("expense", "sale"))])
            .ids
        )
        return [row for row in rows if row["asset_id"] not in deferred_ids]
