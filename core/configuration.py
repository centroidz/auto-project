"""Read configuration relative to the installed program, independent of the caller."""
import json
import os
from pathlib import Path

from .utils import BASE, NAME


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key {key!r}")
        result[key] = value
    return result


def read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique)
    except ValueError as exc:
        raise ValueError(f"{path}: {exc}") from exc


def fields(value, allowed, required=()):
    if not isinstance(value, dict):
        raise ValueError("Expected a JSON object")
    unknown = value.keys() - set(allowed)
    missing = set(required) - value.keys()
    if unknown:
        raise ValueError("Unknown fields: " + ", ".join(sorted(unknown)))
    if missing:
        raise ValueError("Missing fields: " + ", ".join(sorted(missing)))


def label(value, key):
    if not isinstance(value, str) or not value.strip() or not value.isprintable():
        raise ValueError(f"Expected nonempty text for {key}")
    return value


def identifier(value):
    if not NAME.fullmatch(label(value, "id")):
        raise ValueError(f"Invalid identifier {value!r}")
    return value


def categories():
    path = BASE / "config/categories.json"
    items = read_json(path)
    if not isinstance(items, list) or not items:
        raise ValueError(f"{path}: expected a nonempty list of categories")
    result = {}
    for item in items:
        fields(item, {"id", "name"}, {"id", "name"})
        key = identifier(item["id"])
        if key in result or key == "system":
            raise ValueError(f"{path}: duplicate or reserved category {key}")
        result[key] = label(item["name"], "name")
    return result


def project_home(override):
    settings = read_json(BASE / "config/settings.json")
    fields(settings, {"project_home"}, {"project_home"})
    default = label(settings["project_home"], "project_home")
    path = Path(override or os.getenv("AUTO_PROJECT_HOME") or default)
    try:
        return path.expanduser().resolve()
    except RuntimeError as exc:
        raise ValueError(f"Cannot resolve project home {path}") from exc
