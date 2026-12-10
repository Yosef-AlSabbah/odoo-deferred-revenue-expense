# Contributing

Thank you for helping. These apps are free software under the MIT licence: anyone may read, use, change and
redistribute them, and improvements are welcome here.

## Contents

1. [Reporting a problem](#reporting-a-problem)
2. [Proposing a change](#proposing-a-change)
3. [Code rules](#code-rules)
4. [Documentation rule](#documentation-rule)
5. [Your contribution's licence](#your-contributions-licence)

## Reporting a problem

Open an issue with the Odoo version, the app (`account_asset_deferred`...), what you did, what you
expected and what happened.

## Proposing a change

1. Open an issue first for anything bigger than a small fix, so we agree on the approach.
2. Branch from the version branch you change (`19.0`, `18.0`, ...), named `fix/...` or `feat/...`.
3. Keep one subject per pull request, with tests for new behaviour.
4. Sign off every commit (`git commit -s`): it states that you wrote the change and may contribute it.
5. Open the pull request against that version branch. Once merged, the change is ported to the other version
   branches.

## Code rules

- **Small modules**, one subject each; build on Odoo's own mechanisms rather than copying them.
- **One file per model**, named after it; views in `views/`, tests in `tests/`.
- Every file starts with the header
  `# Part of Yousef Al Sabbah's Odoo addons. MIT licence: see the LICENSE file for full copyright and licensing details.`
  (XML and HTML: the same text in a comment).
- Follow Odoo's guidelines: `invisible="..."` expressions (no `attrs`), translatable strings, no SQL where the ORM
  does it.
- Style: `pre-commit run --all-files` must pass (black, ruff, interrogate, XML and YAML checks; CI runs it too).
- Tests: `odoo -d test -i <module> --test-enable --test-tags /<module> --stop-after-init` must pass, on Odoo
  Enterprise for modules that depend on it.
- Plain, direct wording in labels and messages; say what the user can do.

## Documentation rule

Every file, class and public method has a docstring; so does any private helper whose job is not obvious from its
name. Say what it does, what it takes and returns, what it raises and what it changes. Comments explain why the code
does something, not what it does.

- Python files: the docstring goes right after the licence header line.
- `__manifest__.py` is the exception: Odoo reads it as a bare dictionary, so it keeps only the header comment.
- `pre-commit run --all-files` checks the coverage with interrogate and fails under 90%.

## Your contribution's licence

By submitting a contribution you confirm that you wrote it (or may contribute it), and you release it under the MIT
licence of this repository.
