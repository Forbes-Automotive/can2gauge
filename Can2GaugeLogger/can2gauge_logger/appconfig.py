"""The app's own settings, kept between runs in %APPDATA%\\Can2GaugeLogger\\config.json (~/.config elsewhere)."""

from __future__ import annotations

import json
import os
import sys
from dataclasses import asdict, fields

from .engine import EngineConfig


def config_path() -> str:
    if sys.platform == "win32":
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
    else:
        base = os.environ.get("XDG_CONFIG_HOME") or os.path.join(os.path.expanduser("~"), ".config")
    return os.path.join(base, "Can2GaugeLogger", "config.json")


def load(path: str | None = None) -> tuple[EngineConfig, dict]:
    """The engine settings and the window's own (geometry, graph view ...)."""
    path = path or config_path()
    config = EngineConfig()
    extra: dict = {}
    try:
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, ValueError):
        return config, extra
    names = {f.name for f in fields(EngineConfig)}
    for key, value in (data.get("engine") or {}).items():
        if key in names:
            setattr(config, key, value)
    extra = data.get("window") or {}
    return config, extra


def save(config: EngineConfig, extra: dict, path: str | None = None) -> None:
    path = path or config_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    data = {"engine": asdict(config), "window": extra}
    data["engine"]["wifi_password"] = ""  # never kept in plain text: Windows keeps it in the WiFi profile
    temporary = path + ".tmp"
    with open(temporary, "w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2)
    os.replace(temporary, path)
