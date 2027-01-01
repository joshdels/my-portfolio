# apps/porfolio/static/ — CSS & JavaScript

Adds to the root `AGENTS.md`. Plain CSS with no build step or preprocessor, and
one small deferred vanilla-JS file. See `docs/frontend.md` for the full system.

## Structure

- `css/_global.css` — design tokens (`--color-*`, `--font-heading` Lora,
  `--font-body` Inter), the shared reading column `--measure`, and the
  reveal-on-scroll states.
- `css/container.css`, `navbar.css`, `footer.css` — layout shell.
- `css/components/` — `buttons.css`, `cards.css`.
- `css/sections/` — one stylesheet per homepage section or page area.
- `js/navigation.js` — deferred: sticky-nav palette, current-section
  indication, image skeleton reveal, and the IntersectionObserver that reveals
  `[data-reveal]` / `[data-reveal-grid]`. Content works without JavaScript.
- `assets/` — favicon and static images.

## Conventions

- Each page/section loads its own stylesheet alongside the shared ones.
- Content centers on `--measure`; section backgrounds stay full-bleed. Use the
  shared gutter so the navbar, content, and footer edges line up.
- Reuse tokens from `_global.css`; do not hardcode colors or fonts.
- Keep responsive behavior, visible focus, and reduced-motion support.
- `make lint` reformats; `djlint --lint` is read-only.
