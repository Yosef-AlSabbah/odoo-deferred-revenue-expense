# Part of Yousef Al Sabbah's Odoo addons. MIT licence: see the LICENSE file for full copyright and licensing details.
"""Modifying a deferred expense or revenue (asset.modify): only Re-evaluate, as in Odoo 16."""

from odoo import _, models


class AssetModify(models.TransientModel):
    """The Modify wizard of assets, deferred expenses and deferred revenues."""

    _inherit = "asset.modify"

    def _get_selection_modify_options(self):
        """Offer only Re-evaluate for a deferred expense or revenue."""
        if not self.env.context.get("resume_after_pause") and self.env.context.get("asset_type") in (
            "sale",
            "expense",
        ):
            return [("modify", _("Re-evaluate"))]
        return super()._get_selection_modify_options()
