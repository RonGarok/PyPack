"""Safe, timeout-bounded wrapper around pip."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from typing import Sequence

PACKAGE_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
COMMAND_TIMEOUT = 180


class PipCommandError(RuntimeError):
    """Raised when pip cannot be started or returns an error."""


def _get_python() -> list[str]:
    """Find a usable Python command, including when PyPack is frozen."""
    if not getattr(sys, "frozen", False):
        return [sys.executable]

    if sys.platform == "win32":
        launcher = shutil.which("py")
        if launcher:
            return [launcher, "-3"]

    for executable in ("python", "python3"):
        path = shutil.which(executable)
        if path:
            return [path]

    raise PipCommandError(
        "Python est introuvable. Installez Python et ajoutez-le au PATH."
    )


def _run_pip(arguments: Sequence[str], timeout: int = COMMAND_TIMEOUT) -> str:
    command = [*_get_python(), "-m", "pip", "--disable-pip-version-check", *arguments]
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise PipCommandError(
            f"La commande pip a dépassé le délai de {timeout} secondes."
        ) from exc
    except OSError as exc:
        raise PipCommandError(f"Impossible de lancer Python/pip : {exc}") from exc

    if result.returncode != 0:
        details = (result.stderr or result.stdout or "Erreur pip inconnue").strip()
        raise PipCommandError(details[-4000:])
    return result.stdout


def _validate_package_name(name: str) -> str:
    normalized = name.strip()
    if not PACKAGE_NAME_RE.fullmatch(normalized):
        raise ValueError("Nom de paquet invalide.")
    return normalized


def list_installed_packages() -> list[dict[str, str]]:
    output = _run_pip(["list", "--format=json"], timeout=60)
    try:
        packages = json.loads(output)
    except json.JSONDecodeError as exc:
        raise PipCommandError("Réponse JSON invalide renvoyée par pip.") from exc
    if not isinstance(packages, list):
        raise PipCommandError("Format inattendu renvoyé par pip.")
    return [
        {"name": str(item["name"]), "version": str(item["version"])}
        for item in packages
        if isinstance(item, dict) and item.get("name") and item.get("version")
    ]


def install_package(name: str) -> str:
    return _run_pip(["install", _validate_package_name(name)])


def upgrade_package(name: str) -> str:
    return _run_pip(["install", "--upgrade", _validate_package_name(name)])


def uninstall_package(name: str) -> str:
    return _run_pip(["uninstall", "--yes", _validate_package_name(name)])
