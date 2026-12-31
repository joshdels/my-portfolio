# apps/porfolio/templates/ — Django templates

Adds to the root `AGENTS.md` (see its Frontend conventions). Server-rendered
Django templates; no client framework.

- `porfolio/base.html` owns `<head>` metadata, the `<main>` landmark, navbar,
  and footer. Page templates extend it and load their own CSS via the
  `extra_link` block.
- `components/` — reusable partials: `navbar.html`, `footer.html`,
  `project_card.html`. Reuse the project-card markup instead of duplicating it.
- `sections/` — homepage section partials (hero, about, focus, projects,
  testimonials, faq).
- `404.html` / `500.html` must render without the database, CMS queries,
  external fonts, or static assets (they cover outages).

## Rules

- Semantic landmarks and a clear heading hierarchy; visible keyboard focus;
  `prefers-reduced-motion` support.
- Lazy-load below-the-fold images; reserve space with responsive Wagtail
  renditions. Do not lazy-load critical, above-the-fold images.
- Prefer resolved CMS URLs (`{% url %}` / page `.url`) over hardcoded paths.
- House style: no eyebrow / kicker labels; tight, honest copy.

## Lint (read-only)

    uv run djlint apps/porfolio/templates --lint

`make lint` reformats files and is not read-only.
