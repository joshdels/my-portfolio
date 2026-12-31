# .docker/ — containers & deployment

Adds to the root `AGENTS.md`.

- `Dockerfile` — the application image.
- `docker-compose.yml` — production Compose definition.
- `deploy.sh` — the remote release script: applies existing migrations, verifies
  application health, and rolls back to the previous image on failure.

## Cautions (from root)

- The default Docker startup path **applies migrations.** Do not run it while the
  no-migrations restriction is in force.
- The image is built once in CI, published under its commit SHA, and pulled on
  the server; the server does not rebuild the application.
- Deployment is production-affecting. Do not deploy unless explicitly authorized.
