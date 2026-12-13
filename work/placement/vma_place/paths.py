"""Where things live. One copy for every runner and profile (UNIFY.md phase A).

Profiles name a place with a prefix (`REPO/`, `MAIN/`, `W/`, `MW/`); `resolve` turns the prefix into a path."""
from __future__ import annotations
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]                    # vma-indochine
MAIN = Path.home() / "Work/Projects/vietnam-map-archive"      # main checkout (cached sheet files, blind points)
W = REPO / "work/indochine-100k"
MW = MAIN / "work/indochine-100k"

PREFIX = {"REPO": REPO, "MAIN": MAIN, "W": W, "MW": MW}
PYTHON = {"train": str(MAIN / "work/ocr/.venv-train/bin/python"),
          "vlm": str(MAIN / "work/ocr/.venv-local-vlm/bin/python"),
          "default": sys.executable}


def resolve(s: str) -> str:
    """`W/x.json` -> full path; a string without a known prefix is returned unchanged."""
    head, _, rest = s.partition("/")
    if head in PREFIX: return str(PREFIX[head] / rest) if rest else str(PREFIX[head])
    return s


def python(name: str | None) -> str | None:
    """None stays None (stage.py then uses the running interpreter)."""
    return None if name is None else PYTHON[name]
