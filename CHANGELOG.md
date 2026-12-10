# Changelog

All notable changes to these apps. Versions follow Odoo's scheme: `<Odoo series>.<major>.<minor>.<patch>`.

## Deferred Revenues and Expenses 1.0.0 (2026-12-10)

For Odoo 19.0 and 18.0 (`<series>.1.0.0`), Enterprise.

### Added

- Odoo 16's **Deferred Expense Models** and **Deferred Revenue Models** under *Configuration › Management*, and the
  **Deferred Expenses** and **Deferred Revenues** menus, with Odoo 16's lists, forms and labels.
- A bill or invoice posted on a prepaid or deferred revenue account creates the deferred expense or revenue with its
  board, as the account's *Automate* setting and model say.
- Revenue boards with the right signs; Modify Expense and Modify Revenue (re-evaluate); Save as Model; records closed
  when their last entry is posted.
- Odoo 16's chatter messages ("Deferred expense created") and buttons (Def. Expenses, Def. Revenues).
- Assets, Asset Models and the Assets report show fixed assets only.
- English and Arabic.

### Notes

- Tested on Odoo 19.0 and 18.0 Enterprise with the app's tests and Odoo's own Assets tests.
