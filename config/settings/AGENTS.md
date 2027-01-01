# config/settings/ — split settings

Adds to the root `AGENTS.md`. Every module imports from `base.py`.

- `base.py` — shared defaults: installed apps, middleware, Wagtail, storages,
  email, cache.
- `local.py` — `DEBUG=True`, SQLite; local development.
- `test.py` — SQLite, Turnstile in test mode; used by the test suite.
- `build.py` — credential-free settings used only while building the container
  image (filesystem storage, no secrets).
- `prod.py` — PostgreSQL, Backblaze B2 media, production hardening.

## Rules

- `pyproject.toml` and `uv.lock` are the dependency source of truth.
- Keep secrets in the environment, not in these files.
- Do not introduce settings changes that trigger migrations while the
  no-migrations restriction is in force.
- Run tests and checks with `--settings=config.settings.test`.
