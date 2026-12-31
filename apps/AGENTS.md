# apps/ — Django applications

This guide adds to the repository-root `AGENTS.md`; both apply. Read the root
first for positioning, working boundaries, and the stack.

Two installed apps live here:

- `porfolio/` — the main Wagtail + Django application: page models, the contact
  form, SEO plumbing, templates, and static assets. It keeps the Django app
  label `porfolio` deliberately. Do not rename the package to fix the spelling.
- `services/` — a model-free app serving the `/services/` coming-soon page and
  future service work.

## Conventions

- Import paths use `apps.porfolio` and `apps.services`. Model relation labels
  and template namespaces stay `porfolio` / `services`.
- Keep logic in the app it belongs to. Project-wide settings and routing live
  in `config/`.
- Do not add a new app unless the current request authorizes it.

See each app's own `AGENTS.md` for detail.
