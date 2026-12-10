# Part of Yousef Al Sabbah's Odoo addons. MIT licence: see the LICENSE file for full copyright and licensing details.
"""Deferred expenses and deferred revenues created from bills and invoices through their models, their entries,
their closing, and their separation from assets (menus, report, modification)."""

from dateutil.relativedelta import relativedelta
from freezegun import freeze_time

from odoo import Command, fields
from odoo.addons.account.tests.common import AccountTestInvoicingCommon
from odoo.exceptions import ValidationError
from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestDeferredRevenueExpense(AccountTestInvoicingCommon):
    """Odoo 16's deferred expense and revenue models on Odoo 17+ Assets."""

    @classmethod
    def setUpClass(cls):
        """Create a prepaid account and a liability account, each automated by its model."""
        super().setUpClass()
        Account = cls.env["account.account"]
        Asset = cls.env["account.asset"]
        cls.expense_account = cls.company_data["default_account_expense"]
        cls.revenue_account = cls.company_data["default_account_revenue"]
        cls.prepaid_account = Account.create(
            {"name": "Prepaid Insurance", "code": "DEF141", "account_type": "asset_prepayments"}
        )
        cls.unearned_account = Account.create(
            {"name": "Unearned Support", "code": "DEF241", "account_type": "liability_current"}
        )
        cls.expense_model = Asset.create(
            {
                "name": "Insurance - 12 Months",
                "asset_type": "expense",
                "state": "model",
                "account_depreciation_id": cls.prepaid_account.id,
                "account_depreciation_expense_id": cls.expense_account.id,
                "journal_id": cls.company_data["default_journal_misc"].id,
                "method_number": 12,
                "method_period": "1",
                "prorata_computation_type": "constant_periods",
            }
        )
        cls.revenue_model = Asset.create(
            {
                "name": "Support Contract - 12 Months",
                "asset_type": "sale",
                "state": "model",
                "account_depreciation_id": cls.unearned_account.id,
                "account_depreciation_expense_id": cls.revenue_account.id,
                "journal_id": cls.company_data["default_journal_misc"].id,
                "method_number": 12,
                "method_period": "1",
                "prorata_computation_type": "constant_periods",
            }
        )
        cls.prepaid_account.write({"create_asset": "validate", "asset_model_ids": [Command.set(cls.expense_model.ids)]})
        cls.unearned_account.write(
            {"create_asset": "validate", "asset_model_ids": [Command.set(cls.revenue_model.ids)]}
        )

    def _post_move(self, move_type, account, amount, date=None):
        """Create and post a bill or invoice with one line on the account, dated the 1st of this month by default."""
        date = date or fields.Date.today().replace(day=1)
        move = self.env["account.move"].create(
            {
                "move_type": move_type,
                "partner_id": self.partner_a.id,
                "invoice_date": date,
                "date": date,
                "invoice_line_ids": [
                    Command.create(
                        {
                            "name": "Annual contract",
                            "account_id": account.id,
                            "price_unit": amount,
                            "quantity": 1,
                            "tax_ids": [Command.clear()],
                        }
                    )
                ],
            }
        )
        move.action_post()
        return move

    def test_account_types_automate_their_kind(self):
        """Prepaid accounts automate deferred expenses, liabilities deferred revenues, fixed assets assets."""
        self.assertEqual(self.prepaid_account.asset_type, "expense")
        self.assertEqual(self.unearned_account.asset_type, "sale")
        self.assertTrue(self.prepaid_account.can_create_asset)
        self.assertTrue(self.unearned_account.can_create_asset)
        fixed = self.env["account.account"].create({"name": "Trucks", "code": "DEF201", "account_type": "asset_fixed"})
        self.assertEqual(fixed.asset_type, "purchase")
        self.assertFalse(self.expense_account.can_create_asset)

    def test_deferred_expense_from_bill(self):
        """A bill on the prepaid account creates a deferred expense recognised 100.00 a month."""
        bill = self._post_move("in_invoice", self.prepaid_account, 1200.0)
        deferred = bill.asset_ids
        self.assertEqual(len(deferred), 1)
        self.assertEqual(deferred.asset_type, "expense")
        self.assertEqual(deferred.state, "open")
        self.assertEqual(deferred.original_value, 1200.0)
        self.assertEqual(deferred.account_asset_id, self.prepaid_account)
        moves = deferred.depreciation_move_ids
        self.assertEqual(len(moves), 12)
        self.assertEqual(set(moves.mapped("depreciation_value")), {100.0})
        first = moves.sorted("date")[0]
        expense_line = first.line_ids.filtered(lambda line: line.account_id == self.expense_account)
        prepaid_line = first.line_ids.filtered(lambda line: line.account_id == self.prepaid_account)
        self.assertEqual(expense_line.balance, 100.0)
        self.assertEqual(prepaid_line.balance, -100.0)

    def test_deferred_revenue_sign_from_invoice(self):
        """Odoo 16's test: a deferred revenue from an invoice has a positive value and credits the revenue."""
        self.revenue_model.write({"method_number": 1, "prorata_computation_type": "none"})
        invoice = self._post_move("out_invoice", self.unearned_account, 250.0, date="2020-12-31")
        recognition = invoice.asset_ids
        self.assertEqual(recognition.asset_type, "sale")
        self.assertEqual(recognition.original_value, 250)
        revenue_line = recognition.depreciation_move_ids[0].line_ids.filtered(
            lambda line: line.account_id == self.revenue_account
        )
        depreciation_line = recognition.depreciation_move_ids[0].line_ids.filtered(
            lambda line: line.account_id == self.unearned_account
        )
        self.assertEqual(revenue_line.balance, -250)
        self.assertEqual(depreciation_line.balance, 250)

    def test_deferred_revenue_over_twelve_months(self):
        """A yearly support contract is recognised 100.00 a month, each entry crediting the revenue."""
        invoice = self._post_move("out_invoice", self.unearned_account, 1200.0)
        recognition = invoice.asset_ids
        moves = recognition.depreciation_move_ids
        self.assertEqual(len(moves), 12)
        self.assertEqual(set(moves.mapped("depreciation_value")), {100.0})
        for move in moves:
            revenue = move.line_ids.filtered(lambda line: line.account_id == self.revenue_account)
            self.assertEqual(revenue.balance, -100.0)

    def test_closed_when_all_entries_posted(self):
        """A deferred expense is closed once all its entries are posted (Odoo 16)."""
        deferred = self._post_move("in_invoice", self.prepaid_account, 1200.0).asset_ids
        self.assertEqual(deferred.state, "open")
        last_date = max(deferred.depreciation_move_ids.mapped("date"))
        with freeze_time(last_date + relativedelta(days=1)):
            deferred.depreciation_move_ids.filtered(lambda move: move.state == "draft")._post()
        self.assertEqual(deferred.state, "close")

    def test_assets_menus_and_report_show_assets_only(self):
        """Deferrals appear under their own menus, not under Assets nor in the depreciation schedule."""
        deferred = self._post_move("in_invoice", self.prepaid_account, 1200.0).asset_ids
        assets_action = self.env.ref("account_asset.action_account_asset_form")
        expenses_action = self.env.ref("account_asset_deferred.action_account_expense_form")
        Asset = self.env["account.asset"]
        self.assertNotIn(deferred, Asset.search(eval(assets_action.domain)))
        self.assertIn(deferred, Asset.search(eval(expenses_action.domain)))
        self.assertIn(
            self.expense_model,
            Asset.search(eval(self.env.ref("account_asset_deferred.action_account_expense_model_form").domain)),
        )
        self.assertNotIn(
            self.expense_model, Asset.search(eval(self.env.ref("account_asset.action_account_asset_model_form").domain))
        )
        report = self.env.ref("account_asset.assets_report")
        options = report.get_options({"date": {"date_from": "2023-01-01", "date_to": "2023-12-31", "filter": "custom"}})
        rows = self.env["account.asset.report.handler"]._query_values(options)
        self.assertNotIn(deferred.id, [row["asset_id"] for row in rows])

    def test_modify_offers_re_evaluate_only(self):
        """The Modify wizard of a deferral offers Re-evaluate only, as in Odoo 16."""
        deferred = self._post_move("in_invoice", self.prepaid_account, 1200.0).asset_ids
        action = deferred.action_asset_modify()
        wizard = self.env["asset.modify"].browse(action["res_id"]).with_context(action["context"])
        self.assertEqual(wizard.modify_action, "modify")
        options = dict(wizard._fields["modify_action"]._description_selection(wizard.env))
        self.assertEqual(list(options), ["modify"])

    def test_turn_as_deferred(self):
        """Posted journal items are turned into a deferred expense (debit) or revenue (credit)."""
        bill = self._post_move("in_invoice", self.other_account(), 600.0)
        line = bill.line_ids.filtered(lambda aml: aml.account_id.account_type == "asset_current")
        action = line.with_context(active_ids=line.ids).turn_as_deferred()
        self.assertEqual(action["context"]["default_asset_type"], "expense")
        self.assertEqual(
            action["views"][0][0], self.env.ref("account_asset_deferred.view_account_asset_expense_form").id
        )

    def other_account(self):
        """Return a current asset account that does not automate anything."""
        return self.env["account.account"].create(
            {"name": "Other Prepaid", "code": "DEF142", "account_type": "asset_current"}
        )

    def test_deferred_expense_entry_dates(self):
        """The entries fall at each month end of the recognition period."""
        deferred = self._post_move("in_invoice", self.prepaid_account, 1200.0).asset_ids
        dates = deferred.depreciation_move_ids.sorted("date").mapped("date")
        start = fields.Date.today().replace(day=1)
        self.assertEqual(dates[0], start + relativedelta(months=1, days=-1))
        self.assertEqual(dates[-1], start + relativedelta(months=12, days=-1))

    def test_models_under_management_menu(self):
        """Configuration > Management lists Asset, Deferred Revenue and Deferred Expense Models, in that order."""
        asset_models = self.env.ref("account_asset.menu_action_account_asset_model_form")
        self.assertEqual(asset_models.name, "Asset Models")
        management = self.env.ref("account_asset_deferred.menu_finance_config_management")
        self.assertEqual(management.parent_id, self.env.ref("account.menu_finance_configuration"))
        self.assertEqual(
            management.child_id.sorted("sequence").mapped("action"),
            [
                self.env.ref("account_asset.action_account_asset_model_form"),
                self.env.ref("account_asset_deferred.action_account_revenue_model_form"),
                self.env.ref("account_asset_deferred.action_account_expense_model_form"),
            ],
        )

    def test_chatter_says_deferred_expense(self):
        """The chatter says "Deferred expense created", on the record and on its bill, as in Odoo 16."""
        bill = self._post_move("in_invoice", self.prepaid_account, 1200.0)
        bodies = " ".join(bill.asset_ids.message_ids.mapped("body"))
        self.assertIn("Deferred expense created", bodies)
        self.assertIn("Deferred expense created from invoice", bodies)
        self.assertNotIn("Asset created", bodies)
        self.assertIn("A deferred expense has been created for this move", " ".join(bill.message_ids.mapped("body")))

    def test_chatter_says_deferred_revenue(self):
        """The chatter of a deferred revenue says "Deferred revenue created", as in Odoo 16."""
        invoice = self._post_move("out_invoice", self.unearned_account, 1200.0)
        bodies = " ".join(invoice.asset_ids.message_ids.mapped("body"))
        self.assertIn("Deferred revenue created from invoice", bodies)
        self.assertIn("A deferred revenue has been created for this move", " ".join(invoice.message_ids.mapped("body")))

    def test_buttons_name_the_kind(self):
        """The bill links to its Def. Expenses and each entry to its Expense, as Odoo 16's buttons."""
        bill = self._post_move("in_invoice", self.prepaid_account, 1200.0)
        self.assertEqual(bill.linked_asset_type, "expense")
        entry = bill.asset_ids.depreciation_move_ids[:1]
        self.assertEqual(entry.asset_id_display_name, "Expense")
        invoice = self._post_move("out_invoice", self.unearned_account, 1200.0)
        self.assertEqual(invoice.linked_asset_type, "sale")
        self.assertEqual(invoice.asset_ids.depreciation_move_ids[:1].asset_id_display_name, "Revenue")

    def test_modify_window_title(self):
        """The Modify window keeps Odoo 16's title, Modify Asset, for every kind."""
        deferred = self._post_move("in_invoice", self.prepaid_account, 1200.0).asset_ids
        self.assertEqual(deferred.action_asset_modify()["name"], "Modify Asset")

    def test_revenue_re_evaluation_keeps_revenue_signs(self):
        """After a revenue is re-evaluated over 24 months, its new entries still credit the revenue account."""
        recognition = self._post_move("out_invoice", self.unearned_account, 1200.0).asset_ids
        action = recognition.action_asset_modify()
        wizard = self.env["asset.modify"].browse(action["res_id"]).with_context(action["context"])
        wizard.write({"method_number": 24, "name": "Contract extended"})
        wizard.modify()
        entries = recognition.depreciation_move_ids.filtered(lambda move: not move.asset_value_change)
        self.assertTrue(entries)
        for entry in entries:
            revenue = entry.line_ids.filtered(lambda line: line.account_id == self.revenue_account)
            unearned = entry.line_ids.filtered(lambda line: line.account_id == self.unearned_account)
            self.assertLess(revenue.balance, 0, entry.ref)
            self.assertGreater(unearned.balance, 0, entry.ref)
        self.assertAlmostEqual(sum(entries.mapped("depreciation_value")), 1200.0)

    def test_one_model_per_deferral_account(self):
        """A prepaid account takes one Deferred Expense Model, as in Odoo 16."""
        second = self.expense_model.copy({"name": "Insurance - 6 Months", "method_number": 6})
        with self.assertRaises(ValidationError):
            self.prepaid_account.asset_model_ids = [Command.link(second.id)]
