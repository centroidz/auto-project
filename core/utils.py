"""Shared filesystem and subprocess helpers."""
from pathlib import Path
import re
import shlex
import subprocess

BASE = Path(__file__).resolve().parent.parent
NAME = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*")


def output(args, cwd=None):
    return subprocess.check_output(args, text=True, cwd=cwd, stderr=subprocess.DEVNULL,
                                   timeout=8).strip()


def run(args, cwd, **kwargs):
    print("  +", shlex.join(map(str, args)), flush=True)
    subprocess.run(args, cwd=cwd, check=True, **kwargs)


def write_new(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as stream:
        stream.write(content)
