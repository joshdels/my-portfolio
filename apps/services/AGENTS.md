# apps/services/ — services application

Adds to the root `AGENTS.md`. A model-free app. It serves `/services/` through
the named route `services:index`, registered before Wagtail's catch-all in
`config/urls.py`.

- No models, no migrations.
- `templates/services/index.html` extends `porfolio/base.html`;
  `static/css/services.css` holds its styles.
- The page is the current "how I approach / coming-soon" page for future
  freelance offerings. It is marked `noindex, follow` and excluded from the
  sitemap until the offering is ready to publish.

## Layout & copy

- Follows the shared system: content centers on `--measure`, the dark handover
  band is full-bleed, and left/right edges line up with the navbar and footer
  via the shared gutter. See `docs/frontend.md`.
- House style: no eyebrow labels; tight, honest copy. The handover section
  describes **what the client receives**, not internal steps, and does not
  promise accuracy, turnaround, or business outcomes.

## Checks

    uv run python manage.py test apps.services --settings=config.settings.test
    uv run djlint apps/services/templates --lint
