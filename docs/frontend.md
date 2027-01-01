# Frontend guide

Server-rendered Django templates and plain CSS. No build step, bundler, or
preprocessor, and no client framework. One small deferred JavaScript file
progressively enhances the page; everything works without it.

## Templates

- `apps/porfolio/templates/porfolio/base.html` owns `<head>` metadata, the
  `<main>` landmark, the navbar, and the footer. Page templates extend it and
  add their own CSS through the `extra_link` block.
- Reusable partials live in `components/` (`navbar`, `footer`, `project_card`);
  homepage sections live in `sections/`.
- `404.html` / `500.html` render without the database, CMS queries, external
  fonts, or static assets, so they survive an outage.

## Styles

CSS is split by concern and loaded per page:

- `_global.css` — design tokens (`--color-*`, `--font-heading` Lora,
  `--font-body` Inter), the shared reading measure `--measure`, and the
  reveal-on-scroll states.
- `container.css`, `navbar.css`, `footer.css` — the shell.
- `components/` — buttons and cards.
- `sections/` — one stylesheet per homepage section or page area;
  `apps/services/static/css/services.css` styles the services page.

### Layout system

- **Reading measure.** Content centers on `--measure` (82rem) so headings,
  body, and the footer line up on wide screens.
- **Full-bleed bands.** Section backgrounds (for example the footer and the
  services handover) run edge-to-edge while their content stays on `--measure`.
- **Shared gutter.** A `clamp(1.5rem, 5vw, 4rem)` side padding keeps the navbar,
  page content, and footer on the same left and right edges on small screens.
- Reuse tokens; do not hardcode colors or fonts.

### House style

- No eyebrow / kicker labels.
- Tight, honest copy; plain language over jargon. Describe real deliverables,
  not promises or unsupported outcomes.
- Semantic landmarks, clear heading order, visible keyboard focus, and
  `prefers-reduced-motion` support.
- Lazy-load below-the-fold images and reserve their space with responsive
  Wagtail renditions; never lazy-load critical, above-the-fold images.

## JavaScript

`static/js/navigation.js` (deferred) handles the sticky-navigation palette,
current-section indication, image skeleton reveal, and the IntersectionObserver
that reveals `[data-reveal]` / `[data-reveal-grid]` elements.

## Checks

    uv run djlint apps/porfolio/templates apps/services/templates --lint   # read-only

`make lint` reformats templates and is not a read-only check.
