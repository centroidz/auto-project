"""Probe only known executables and capabilities. No commands come from metadata."""
import importlib.util
import re
import subprocess
import sys

from .utils import output

COMMANDS = {
    "git": ["git", "--version"],
    "node": ["node", "--version"],
    "npm": ["npm", "--version"],
    "php": ["php", "-v"],
    "composer": ["composer", "--version", "--no-ansi"],
}
MINIMUM = {"git": "2.28", "python": "3.10", "node": "22.12", "npm": "10",
           "php": "8.3", "composer": "2.2", "sqlite": "3.35"}
CAPABILITIES = {"venv", "node-sqlite", "extensions"}
PHP_EXTENSIONS = set("ctype curl dom fileinfo filter hash mbstring openssl pcre pdo "
                     "pdo_sqlite session tokenizer xml xmlwriter".split())


def validate_requirements(requirements):
    if not isinstance(requirements, dict):
        raise ValueError("requirements must be an object")
    for key, rule in requirements.items():
        if key not in MINIMUM and key not in CAPABILITIES:
            raise ValueError(f"Unknown requirement {key}")
        if rule is True:
            continue
        if key in CAPABILITIES or not isinstance(rule, str) or not re.fullmatch(r">=[0-9]{1,6}(?:\.[0-9]{1,6}){0,2}", rule):
            raise ValueError(f"Invalid requirement for {key}: use true or a supported >= version")


def version(value):
    return tuple(int(n) for n in (value.split(".") + ["0", "0"])[:3])


def probe(key, rule):
    if key == "venv":
        ok = all(importlib.util.find_spec(k) for k in ("venv", "ensurepip"))
        return ok, "available" if ok else "Install python3-venv for this interpreter"
    try:
        if key == "node-sqlite":
            output(["node", "-e", "require('node:sqlite')"])
            return True, "available"
        if key == "extensions":
            missing = PHP_EXTENSIONS - set(output(["php", "-m"]).lower().splitlines())
            return not missing, "available" if not missing else "Enable PHP " + ", ".join(sorted(missing))
        minimum = MINIMUM[key]
        if rule is not True and version(rule[2:]) > version(minimum):
            minimum = rule[2:]
        if key == "python":
            found = sys.version.split()[0]
        elif key == "sqlite":
            import sqlite3
            found = sqlite3.sqlite_version
        else:
            match = re.search(r"\d+\.\d+(?:\.\d+)?", output(COMMANDS[key]))
            found = match.group() if match else "0"
        return version(found) >= version(minimum), f"{found} (requires >={minimum})"
    except (ImportError, OSError, subprocess.SubprocessError):
        if key == "node-sqlite":
            return False, "Use Node 22.13+ with built-in SQLite"
        if key == "extensions":
            return False, "PHP modules unavailable"
        return False, f"Install {key} >={minimum}"


def inspect_tools(template=None):
    if template is None:
        requirements = dict.fromkeys([*MINIMUM, *sorted(CAPABILITIES)], True)
    else:
        requirements = {"git": True, "python": True, **template.requirements}
    return {key: probe(key, rule) for key, rule in requirements.items()}


def show_checks(status):
    print("\nAUTO-PROJECT   /   system check")
    for key, (ok, detail) in status.items():
        print(f"  {'OK' if ok else '--'}  {key:12} {detail}")
    print("Only Git and Python are needed for files-only mode.")
