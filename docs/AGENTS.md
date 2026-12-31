# docs/ — project documentation

Adds to the root `AGENTS.md`. Human-facing documentation. Keep it accurate and
in sync with the code and the root `AGENTS.md`.

- `architecture.md` — system shape; content, contact, and CI/CD flows; frontend
  and SEO internals.
- `installation.md` — local setup, Wagtail bootstrap, Docker, and checks.
- `seo.md` — public positioning and the publishing guide.
- `frontend.md` — the CSS/layout system and template conventions.

## Rules

- Match the careful junior-GIS positioning in the root `AGENTS.md`. Do not
  overstate capability, credentials, or outcomes, and never invent clients,
  results, or testimonials.
- When you change behavior, update the doc that covers it and the README's
  documentation index.
- Flag current restrictions (no migrations; frozen models) wherever a reader
  might otherwise run them.
