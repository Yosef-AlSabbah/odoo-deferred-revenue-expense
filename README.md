<p align="center">
  <img src="account_asset_deferred/static/description/banner.png" alt="Deferred Revenues and Expenses for Odoo: Odoo 16's deferred models, back on Odoo 18+" width="100%">
</p>

<h1 align="center">Deferred Revenues and Expenses for Odoo</h1>

<p align="center"><b>Odoo 16's Deferred Expense Models and Deferred Revenue Models, back on Odoo 18 and 19.</b><br>
Post a bill on a prepaid account and its deferred expense, with its monthly schedule, is created by itself.</p>

<p align="center">
  <img alt="Odoo 18.0 | 19.0" src="https://img.shields.io/badge/Odoo-18.0%20%7C%2019.0-714B67">
  <img alt="Odoo Enterprise" src="https://img.shields.io/badge/edition-Enterprise-875A7B">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-4A2F43"></a>
  <img alt="Price: free" src="https://img.shields.io/badge/price-free-2F6B4F">
  <img alt="Languages: English, Arabic" src="https://img.shields.io/badge/languages-English%20%7C%20%D8%A7%D9%84%D8%B9%D8%B1%D8%A8%D9%8A%D8%A9-5E5560">
  <a href="https://github.com/psf/black"><img alt="Code style: black" src="https://img.shields.io/badge/code%20style-black-000000"></a>
  <a href="https://github.com/astral-sh/ruff"><img alt="Linted with ruff" src="https://img.shields.io/badge/lint-ruff-D7FF64"></a>
</p>

> [!NOTE]
> **Free software, MIT licence.** Use, change, publish and sell it, also commercially, as long as the copyright
> notice and the credits to Yousef M. Y. Al Sabbah stay with it ([LICENSE](LICENSE), [COPYRIGHT](COPYRIGHT)).

## What you get

| | |
| :--- | :--- |
| **Deferred Expense Models** and **Deferred Revenue Models** | under *Configuration › Management*, next to Asset Models, as in Odoo 16 |
| **Deferred Expenses** and **Deferred Revenues** | created from bills and invoices on prepaid and deferred revenue accounts, each with its monthly Expense Board or Revenue Board |
| **Odoo 16 behaviour** | the same forms, labels, chatter messages, buttons, re-evaluation and closing; assets stay assets |
| **Tested** | the app's own tests, and Odoo's Assets tests still pass with it installed |
| **Languages** | English and Arabic |

<p align="center">
  <img src="account_asset_deferred/static/description/screenshots/menu.png" alt="Configuration › Management: Asset, Deferred Revenue and Deferred Expense Models" width="49%">
  <img src="account_asset_deferred/static/description/screenshots/board.png" alt="A deferred expense from a 24,000.00 insurance bill, 2,000.00 a month on its Expense Board" width="49%">
</p>

## Contents

1. [Installing](#installing)
2. [How it works](#how-it-works)
3. [How this code is organised](#how-this-code-is-organised)
4. [Code style](#code-style)
5. [Versions](#versions)

## Installing

Technical name: `account_asset_deferred`. It needs Odoo Enterprise's Assets app (`account_asset`). Put the folder
from the branch matching your Odoo version in an add-ons path, update the apps list and install
**Deferred Revenues and Expenses**.

```bash
git clone -b 19.0 https://github.com/Yosef-AlSabbah/odoo-deferred-revenue-expense.git
```

## How it works

**The problem.** Up to Odoo 16, accountants kept a **Deferred Expense Model** for each kind of prepaid cost
(insurance, rent, licences) and a **Deferred Revenue Model** for each kind of unearned income, under *Accounting ›
Configuration › Management*. The model sat on the prepaid account: a bill posted on it created the deferred expense
and its monthly schedule. Odoo 17 removed those menus; deferrals now use a Start Date and an End Date on each bill
line, all on one company Deferred Expense Account.

**The app.** It brings the Odoo 16 way back on top of Odoo's Assets app (`account_asset`), with Odoo 16's menus,
forms and labels:

| Menu | What it holds |
| :--- | :--- |
| *Configuration › Management › Deferred Expense Models* | Number of months, computation, the prepaid account and the expense account |
| *Configuration › Management › Deferred Revenue Models* | The same for unearned income: the deferred revenue account and the income account |
| *Deferred Expenses* and *Deferred Revenues* (next to Assets) | The records, each with its Expense Board or Revenue Board, Modify Expense or Modify Revenue (re-evaluate), Save as Model |

A prepaid account's type decides what a bill on it creates, as in Odoo 16: Prepayments and Current Assets give a
deferred expense, Current and Non-current Liabilities a deferred revenue, Fixed and Non-current Assets an asset. The
Assets menu, Asset Models and the Assets report keep showing fixed assets only.

Where the menus are: Odoo 19 puts the records under *Accounting › Assets & Liabilities*, Odoo 18 under *Accounting*.
Odoo 19 has no *Configuration › Management* section, so the app adds one
and moves *Asset Models* into it, as in Odoo 16; uninstalling the app puts *Asset Models* back.

**Setting it up.**

1. Create the prepaid and deferred revenue accounts you need, for example *Prepaid Insurance* (type Prepayments) and
   *Unearned Support* (type Current Liabilities).
2. In *Accounting › Configuration › Management*, create a **Deferred Expense Model** (name, number of months, the
   prepaid account, the expense account) and, for income, a **Deferred Revenue Model**.
3. Open the prepaid account, tab **Automation**: set *Automate Deferred Expense* to *Create in draft* or *Create and
   validate* and pick the model.
4. Post bills on the prepaid account. The monthly entries are posted on their date by Odoo's scheduled action that
   posts draft entries; the record closes when the last one is posted.

**Differences from Odoo 16.** The behaviour, menus, forms, labels, chatter messages and buttons follow Odoo 16's
code. On purpose, three things differ: the Group By of Deferred Expense Models names its accounts the right way
round (Odoo 16 swapped *Expense Account* and *Deferred Expense Account* there); the deferred forms hide the fields
Odoo 17 and later added for assets (asset group, properties); and the menus sit where each version keeps Assets.

**Known limits.** On install, existing records take their kind from the account of their journal items: records
from a prepaid account become deferred expenses, records from a liability account deferred revenues. Review them
after installing on a database that already has assets. Odoo's own deferral on bill lines
(Start Date, End Date) is not changed: use one way or the other for a given account.

## How this code is organised

| Path | What it holds |
| :--- | :--- |
| `account_asset_deferred/models/account_account.py` | Which kind (asset, deferred expense, deferred revenue) each account type creates, and the form it opens |
| `account_asset_deferred/models/account_asset.py` | The `asset_type` field on `account.asset`, the revenue sign, and the forms and wizard labels per kind |
| `account_asset_deferred/models/account_move.py` | Revenue entries with the right sign, closing a record when its last entry is posted, and turning a journal item into a deferral |
| `account_asset_deferred/models/account_assets_report.py` | The Assets report without deferred expenses and revenues |
| `account_asset_deferred/wizard/asset_modify.py` | Modify Expense and Modify Revenue offer Re-evaluate only, as in Odoo 16 |
| `account_asset_deferred/views/` | Odoo 16's lists, forms, actions and menus for the four kinds of records, and the account's Automation tab |
| `account_asset_deferred/tests/` | Tests, run by Odoo with `--test-enable` (Odoo Enterprise needed) |
| `*/i18n/`, `*/static/description/` | Translations (Arabic); the Odoo Apps store page and images |

Each Python file starts with a docstring that says what it holds; read those for the details.

## Code style

The code is formatted with black and checked with ruff (line length 120), docstring coverage is checked with
interrogate (at least 90%), and XML and YAML files are checked, on every push and pull request. Run the same checks
before you commit:

```bash
pip install pre-commit
pre-commit run --all-files
```

`.editorconfig` sets the basics for editors (UTF-8, LF, final newline, indent).

## Versions

One branch per Odoo version: `19.0` and `18.0`. Use the branch of the Odoo version your company runs.

| App | Version | Odoo |
| :--- | :--- | :--- |
| Deferred Revenues and Expenses | 1.0.0 | 18.0, 19.0 (Enterprise) |

---

<sub>Copyright (c) 2026 Yousef M. Y. Al Sabbah, MIT licence. Published by <a href="https://sudoo.sh">Sudoo.sh</a>; support: <a href="mailto:support@sudoo.sh">support@sudoo.sh</a>. Odoo is a trademark of Odoo S.A.; these apps are not affiliated with Odoo S.A.</sub>
