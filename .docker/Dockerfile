# syntax=docker/dockerfile:1

FROM python:3.14-slim AS builder

WORKDIR /app

ARG UV_VERSION=0.13.9

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PROJECT_ENVIRONMENT=/opt/venv

RUN pip install --no-cache-dir "uv==${UV_VERSION}"

COPY pyproject.toml uv.lock ./

RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev --no-install-project

COPY . .

RUN DJANGO_SETTINGS_MODULE=config.settings.build \
    /opt/venv/bin/python manage.py collectstatic --noinput --clear


FROM python:3.14-slim AS runtime

ARG VCS_REF=local

LABEL org.opencontainers.image.revision="${VCS_REF}"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH"

WORKDIR /app

# Clear CVE-2025-47273 (setuptools PackageIndex path traversal) from the base
# image's /usr/local. Two things ship the vulnerable 70.3.0 in python:3.14-slim,
# and Trivy's python-pkg scanner flags both; neither is a project dependency, so
# both are handled here rather than via uv.lock:
#   1. pip's vendored manifests -- pip/_vendor/vendor.txt pins
#      "setuptools==70.3.0" and pip/_vendor/bom.cdx.json (a CycloneDX SBOM)
#      lists the same. pip ships no setuptools code, but Trivy reads these
#      manifests and reports the pin as an installed package. They are plain
#      metadata that pip never imports at runtime, so deleting them is safe and
#      is what actually clears the finding.
#   2. setuptools itself, if present, must be at or past the fixed release.
# --force-reinstall collapses any old dist-info in this layer so a cached gha
# build layer can never leave vulnerable 70.3.0 metadata behind.
RUN pip install --no-cache-dir --upgrade --force-reinstall "setuptools>=78.1.1" \
    && rm -f /usr/local/lib/python*/site-packages/pip/_vendor/vendor.txt \
             /usr/local/lib/python*/site-packages/pip/_vendor/bom.cdx.json \
    && python -c "import importlib.metadata as m; assert tuple(map(int, m.version('setuptools').split('.')[:2])) >= (78, 1), m.version('setuptools')"

COPY --from=builder /opt/venv /opt/venv
COPY --from=builder /app /app

# The /usr/local patch above cannot reach the project environment, which is
# copied in afterwards. A clean `uv sync` never installs setuptools into
# /opt/venv, but a stale GHA build-cache layer can leave the vulnerable 70.3.0
# behind there, past the /usr/local fix. setuptools is not a runtime
# dependency, so purge any copy from the venv, then fail the build if a
# setuptools older than the CVE-2025-47273 fix survives anywhere in the image.
# This step always runs even when upstream layers are cache hits, so the shipped
# image is deterministic regardless of what the build cache carried forward.
RUN rm -rf /opt/venv/lib/python*/site-packages/setuptools \
           /opt/venv/lib/python*/site-packages/setuptools-*.dist-info \
           /opt/venv/lib/python*/site-packages/pkg_resources \
           /opt/venv/lib/python*/site-packages/_distutils_hack \
           /opt/venv/lib/python*/site-packages/distutils-precedence.pth \
    && python - <<'PY'
from pathlib import Path
import sys

site_packages = [
    Path('/usr/local/lib') / f'python{sys.version_info.major}.{sys.version_info.minor}' / 'site-packages',
    Path('/opt/venv/lib') / f'python{sys.version_info.major}.{sys.version_info.minor}' / 'site-packages',
]
bad = []
found = []
for directory in site_packages:
    for path in directory.glob('setuptools-*.dist-info'):
        version = path.name.removeprefix('setuptools-').removesuffix('.dist-info')
        found.append((str(path), version))
        try:
            parts = tuple(int(n) for n in version.split('.')[:2])
        except ValueError:
            continue
        if parts < (78, 1):
            bad.append((str(path), version))
    # pip's vendored manifests pin setuptools==70.3.0, which Trivy reports as an
    # installed package. They must have been stripped in the patch step above.
    for manifest in ('pip/_vendor/vendor.txt', 'pip/_vendor/bom.cdx.json'):
        leftover = directory / manifest
        if leftover.exists():
            bad.append((str(leftover), 'pip-vendored setuptools pin'))
if bad:
    sys.exit("Vulnerable setuptools present: %r" % (bad,))
print('setuptools OK:', found)
PY

RUN groupadd --system portfolio \
    && useradd --system --gid portfolio --home-dir /app --shell /usr/sbin/nologin portfolio \
    && chown -R portfolio:portfolio /app

USER portfolio

EXPOSE 8000

CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "2", "--threads", "4", "--worker-class", "gthread", "--timeout", "45", "--graceful-timeout", "30", "--keep-alive", "5", "--max-requests", "1000", "--max-requests-jitter", "100", "--access-logfile", "-", "--error-logfile", "-", "--log-level", "info"]
