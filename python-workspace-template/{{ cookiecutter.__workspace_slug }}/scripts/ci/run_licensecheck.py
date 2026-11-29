#!/usr/bin/env python3
"""Run licensecheck for every package in the workspace.

A virtual workspace root has no ``[project]`` table to check, and licensecheck
cannot resolve a member's dependency on another member (it reads it as an
editable ``-e file://`` line and crashes). So for each member, and for the root
when it is a package itself, this script exports that package's own third-party
dependencies with ``uv export --no-emit-workspace`` and runs licensecheck on the
list from the package's folder, so its declared license is the one compared.
The run fails when any package fails.

Extra arguments are passed on to licensecheck, for example ``--zero``.
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def is_package(pyproject: Path) -> bool:
    """Return whether a pyproject.toml declares a package (a ``[project]`` table)."""
    if not pyproject.is_file():
        return False
    with pyproject.open("rb") as handle:
        return "project" in tomllib.load(handle)


def package_name(pyproject: Path) -> str:
    """Return the package name in a pyproject.toml's ``[project]`` table."""
    with pyproject.open("rb") as handle:
        return str(tomllib.load(handle)["project"]["name"])


def targets(root: Path) -> list[Path]:
    """Return the folders to check: a package root first, then each member."""
    folders = [root] if is_package(root / "pyproject.toml") else []
    members = sorted(path.parent for path in root.glob("projects/*/pyproject.toml"))
    packages = [member for member in members if is_package(member / "pyproject.toml")]
    return folders + packages


def export_command(name: str, output: Path) -> list[str]:
    """Return the uv command that lists a package's own third-party dependencies."""
    return [
        "uv",
        "export",
        "--package",
        name,
        "--no-emit-workspace",
        "--no-hashes",
        "--no-default-groups",
        "--format",
        "requirements-txt",
        "--output-file",
        str(output),
    ]


def check_command(requirements: Path, extra: list[str]) -> list[str]:
    """Return the licensecheck command for an exported requirements list."""
    return [
        sys.executable,
        "-m",
        "licensecheck",
        "--requirements-paths",
        str(requirements),
        *extra,
    ]


def combined(codes: list[int]) -> int:
    """Return the first non-zero exit status, or 0 when every run passed."""
    return next((code for code in codes if code), 0)


def check(folder: Path, extra: list[str]) -> int:
    """Export one package's third-party dependencies and run licensecheck on them."""
    name = package_name(folder / "pyproject.toml")
    with tempfile.TemporaryDirectory() as scratch:
        requirements = Path(scratch) / "requirements.txt"
        exported = subprocess.run(
            export_command(name, requirements), cwd=ROOT, check=False
        )
        if exported.returncode:
            return exported.returncode
        checked = subprocess.run(
            check_command(requirements, extra), cwd=folder, check=False
        )
        return checked.returncode


def main() -> int:
    """Run licensecheck for every target folder and return the combined status."""
    folders = targets(ROOT)
    if not folders:
        print("No package to check yet: the workspace has no members.")
        return 0
    codes = []
    for folder in folders:
        print(f"== licensecheck: {folder.relative_to(ROOT).as_posix()}", flush=True)
        codes.append(check(folder, sys.argv[1:]))
    return combined(codes)


if __name__ == "__main__":
    sys.exit(main())
