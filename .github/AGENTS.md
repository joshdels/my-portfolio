# .github/ — CI/CD

Adds to the root `AGENTS.md`.

- `workflows/ci.yml` — on every push and pull request targeting `main`: run the
  Django tests in Docker, then build and publish one immutable commit-SHA image.
  On push to `main`, deploy to production over SSH.

## Rules

- A push to `main` is deployment-affecting. Do not push or deploy unless
  explicitly authorized.
- Keep the tested image immutable: build once, publish under the commit SHA,
  pull it on the server.
- Tests gate build and deploy. Do not weaken or skip that gate.
