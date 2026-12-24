# rgs-django-utils — Claude notes

This file is loaded when Claude works inside this repository. It captures
conventions that aren't obvious from the code alone. Downstream consumer
projects (`waterworks`, `urbanworks`, …) get their own `CLAUDE.md`.

## Repo layout: two packages

| Package              | Directory                      | Import name          |
| -------------------- | ------------------------------ | -------------------- |
| `rgs-django-utils`   | `packages/rgs-django-utils/`   | `rgs_django_utils`   |
| `rgs-django-spatial` | `packages/rgs-django-spatial/` | `rgs_django_spatial` |

- Each package has its own `pyproject.toml`, `CHANGELOG.md`, `README.md`,
  tests and version. `rgs-django-spatial` builds on `rgs-django-utils`; the
  reverse import is not allowed (utils must stay usable without maps).
- The root holds what is shared: one pixi workspace (`pixi.toml`,
  `pixi.lock`) with both packages as editable path-deps, CI, pre-commit and
  Dependabot. The paths in the sections below are relative to
  `packages/rgs-django-utils/`; the notes for spatial are in
  `packages/rgs-django-spatial/CLAUDE.md`.
- A change that touches both packages goes in one PR. CI (`test.yml`, job
  `changes`) runs the spatial tests on every utils change as well.
- Consumers pin each package on its own tag with `subdirectory`:
  `{ git = "…/rgs-django-utils.git", tag = "rgs-django-utils@x.y.z",
  subdirectory = "packages/rgs-django-utils" }`. Tags up to `v0.19.0`
  predate the move and have the package in the repo root.

## Workflow

- **Branch first.** Never edit on `main`. Work in a separate git worktree
  (skill `superpowers:using-git-worktrees`); the main checkout stays on `main`.
- **Push once, when done.** Commit locally while working. When the task is
  finished and tests and `pixi run quality` pass, push and run `gh pr create`
  in one go; no separate confirmation needed. Tag pushes and merges need an
  explicit request from the user.
- **Quality gate = `pixi run quality`.** Runs `pre-commit run
  --all-files`, which is the exact set of checks CI runs via
  `tox -e quality`. Don't invoke raw `ruff` for "is this clean?" —
  use the task so pixi / pre-commit / CI stay aligned.
- **Tests of utils need PostGIS on port 5431.** `pixi run tests-utils` will
  fail loudly if no database is reachable (CI uses
  `postgis/postgis:18-3.6-alpine` with user and password `postgres`). The
  spatial tests (`pixi run tests-spatial`) run on sqlite.

## Codebase patterns

- **`Config(...)` per field is the public API.** The
  `dj_extended_models` module wraps `django.contrib.gis.db.models` so
  every field can carry Hasura permissions, presets, documentation and
  form metadata in one place. New models should use this, not the raw
  Django field classes.
- **`setup_django()` is only for *script-mode* command files.** Modules
  in `rgs_django_utils/commands/` and `rgs_django_utils/management/commands/`
  are sometimes run as `python -m` — they call `setup_django()` inside
  `if __name__ == "__main__":` and have an E402 exemption in
  `pyproject.toml`. Regular library modules (under `database/`,
  `models/`, `utils/`, …) must keep imports at the top.
- **Numpy-style docstrings.** Ruff lint enforces `pydocstyle` (`D`)
  with the numpy convention. The core ruff rules live in `ruff-gedeeld.toml`,
  a copy of the shared config from `GetThePointGit/rgs-dev-config`
  (`docs/dependencies.md` there); never edit the copy, run
  `rgs-config sync-ruff .` instead. Repo-specific exceptions go in
  `pyproject.toml` (`extend-exclude`, `extend-per-file-ignores`). Class-level docstrings on tiny helpers
  can be skipped (`D1` is ignored), but public callables get a short
  summary plus `Parameters` / `Returns`.
- **Tests don't get adapted to make them pass.** If a test fails,
  investigate the root cause first, propose a fix, then change either
  the test or the code — never silently flip the expected value.

## Release flow

1. Bump `__version__` in `rgs_django_utils/__init__.py`.
2. Add a section to `CHANGELOG.md` (rename `[Unreleased]` →
   `[x.y.z] - YYYY-MM-DD` on release).
3. Commit on a feature branch, open a PR, get CI green.
4. After merge to `main`, tag with `git tag rgs-django-utils@X.Y.Z` (only
   push the tag on explicit instruction). The old form `vX.Y.Z` ended with
   `v0.19.0`.
5. `pixi run publish-test-utils` → smoke-test from Test PyPI →
   `pixi run publish-utils`.

## Useful entry points for investigation

- Datamodel + Hasura metadata —
  `rgs_django_utils/database/dj_extended_models.py`,
  `rgs_django_utils/database/permission_helper.py`,
  `rgs_django_utils/commands/hasura_permissions.py`
- Migration + DB sync chain —
  `rgs_django_utils/management/commands/migrate_and_update.py`
- JWT auth — `rgs_django_utils/utils/authorization.py`
- Runtime logging to Postgres —
  `rgs_django_utils/logging/logging/`
- Bulk upserts —
  `rgs_django_utils/database/upsert_multiple_data.py`

See the **Module map** section in `README.md` for the full path index.
