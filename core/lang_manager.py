"""Persistent, defensive application configuration."""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

DEFAULT_CONFIG: dict[str, str] = {"language": "en"}


def _config_path() -> Path:
    """Return a per-user writable configuration path."""
    if os.name == "nt":
        root = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
    else:
        root = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    return root / "pypack" / "config.json"


CONFIG_FILE = _config_path()


def load_config() -> dict[str, Any]:
    """Load configuration, recovering safely from missing or malformed files."""
    try:
        with CONFIG_FILE.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
        if not isinstance(data, dict):
            return DEFAULT_CONFIG.copy()
        config = DEFAULT_CONFIG.copy()
        config.update(data)
        if not isinstance(config.get("language"), str):
            config["language"] = DEFAULT_CONFIG["language"]
        return config
    except (OSError, json.JSONDecodeError, TypeError):
        return DEFAULT_CONFIG.copy()


def save_config(config: dict[str, Any]) -> None:
    """Atomically persist configuration without risking a partial JSON file."""
    if not isinstance(config, dict):
        raise TypeError("La configuration doit être un dictionnaire.")
    CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
    temporary = CONFIG_FILE.with_suffix(".json.tmp")
    with temporary.open("w", encoding="utf-8") as handle:
        json.dump(config, handle, ensure_ascii=False, indent=4)
        handle.write("\n")
    temporary.replace(CONFIG_FILE)
