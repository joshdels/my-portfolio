# config/ — project configuration

Adds to the root `AGENTS.md`. Django project wiring: settings, URLs, middleware,
and WSGI/ASGI entry points.

- `settings/` — split settings (see its own `AGENTS.md`).
- `urls.py` — **route order matters.** `healthz/`, then `services/`, then crawl
  routes (`robots.txt`, `llms.txt`, `sitemap.xml`), then `django-admin/`,
  Wagtail `admin/`, the contact app under `guest/`, and finally the Wagtail
  catch-all `""`. `handler404` / `handler500` render database-free error pages.
- `middleware.py` — `PublicPageCacheMiddleware` caches anonymous public Wagtail
  `GET`/`HEAD` responses. Admin, `django-admin`, `guest/`, `services/`,
  `healthz/`, `robots.txt`, `sitemap.xml`, forms, and previews are excluded.

## Rules

- Keep crawl and named routes ahead of the Wagtail catch-all.
- Configuration comes from `.env`; never commit secrets or print `.env`.
- Changes here are project-wide; stay within the current request's scope and the
  no-migrations restriction.
