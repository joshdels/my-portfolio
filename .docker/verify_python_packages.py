"""Check locked runtime packages and the Dockerfile's setuptools floor."""

from importlib.metadata import PackageNotFoundError, distributions, version
from pathlib import Path
import re
import sys
import tomllib


PROJECT_ROOT = Path(__file__).resolve().parent.parent
LOCKED_PACKAGES = ("certifi", "djangorestframework", "pillow", "soupsieve")


def numeric_version(value):
    # These patch floors require stable, dotted numeric releases. Reject a
    # prerelease or unexpected format instead of accidentally treating it as
    # a patched release.
    if not re.fullmatch(r"[0-9]+(?:\.[0-9]+)*", value):
        raise ValueError(f"unsupported version format: {value}")
    return tuple(int(part) for part in value.split("."))


def check_versions():
    failures = []
    with (PROJECT_ROOT / "uv.lock").open("rb") as lock_file:
        packages = tomllib.load(lock_file)["package"]
    locked = {package["name"]: package["version"] for package in packages}
    dockerfile = (PROJECT_ROOT / ".docker/Dockerfile").read_text()
    match = re.search(r'"setuptools>=([0-9]+(?:\.[0-9]+)*)"', dockerfile)
    if not match:
        print("setuptools minimum missing from Dockerfile", file=sys.stderr)
        return 1

    for name in LOCKED_PACKAGES:
        if name not in locked:
            failures.append(f"{name}: missing from uv.lock")
            continue
        try:
            actual = version(name)
            if actual != locked[name]:
                failures.append(f"{name}={actual} (locked: {locked[name]})")
        except (PackageNotFoundError, ValueError) as exc:
            failures.append(f"{name}: {exc}")

    # The runtime venv intentionally has no setuptools. Inspect the base
    # Python installation that the Dockerfile patches.
    site_packages = Path(sys.base_prefix) / "lib" / (
        f"python{sys.version_info.major}.{sys.version_info.minor}"
    ) / "site-packages"

    # pip's vendored manifests pin a vulnerable setuptools (==70.3.0), which
    # Trivy's python-pkg scanner reports as an installed package even though no
    # setuptools code is shipped there. The Dockerfile deletes these manifests;
    # fail if any survived.
    for manifest in ("pip/_vendor/vendor.txt", "pip/_vendor/bom.cdx.json"):
        if (site_packages / manifest).exists():
            failures.append(f"{manifest}: pip-vendored setuptools pin not removed")

    installed = [
        dist.version
        for dist in distributions(path=[str(site_packages)])
        if dist.metadata["Name"].lower() == "setuptools"
    ]
    if len(installed) != 1:
        failures.append(f"setuptools: expected one base installation, found {len(installed)}")
    else:
        try:
            if numeric_version(installed[0]) < numeric_version(match.group(1)):
                failures.append(f"setuptools={installed[0]} (needs >= {match.group(1)})")
        except ValueError as exc:
            failures.append(f"setuptools: {exc}")

    if failures:
        print("\n".join(failures), file=sys.stderr)
        return 1
    print("Locked Python packages and setuptools minimum verified")
    return 0


if __name__ == "__main__":
    sys.exit(check_versions())
