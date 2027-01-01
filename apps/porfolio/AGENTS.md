# apps/porfolio/ — portfolio application

Adds to the root `AGENTS.md`. The portfolio is routed through Wagtail; this app
owns the page types, the contact flow, SEO plumbing, templates, and styles.

## Layout

- `models/` — Wagtail page types and data models (`home.py`, `projects.py`,
  `contact.py`, `testimonials.py`). **Frozen under the current restriction.**
- `migrations/` — schema history. **Frozen under the current restriction.**
- `views.py`, `forms.py` — contact-inquiry handling and email notification.
- `seo.py` — `robots.txt`, `llms.txt`, and the contact sitemap entry.
- `templatetags/portfolio_tags.py` — resolves the project-index URL and builds
  SEO/meta from existing Wagtail fields (no new content fields needed).
- `templates/`, `static/` — server-rendered HTML and plain CSS/JS. Each has its
  own `AGENTS.md`.
- `test/` — Django tests (`test_contact`, `test_models`, `test_pages`,
  `test_seo`).
- `management/commands/warm_renditions.py` — warms Wagtail image renditions.

## Hard rules (from root)

- Do **not** modify `models/` or `migrations/`, and do **not** generate or apply
  migrations, unless the user explicitly lifts that restriction.
- Keep the app label `porfolio` and the existing table / content-type names.
- Prefer resolved Wagtail URLs over hardcoded paths. Use existing Wagtail SEO
  fields before proposing new ones.
- Distinguish source-code findings from verified production behavior.

## Tests

    uv run python manage.py test apps.porfolio --settings=config.settings.test
