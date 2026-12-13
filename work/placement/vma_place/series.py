"""Series profiles: one JSON per series in profiles/. Rule: ../gates/profiles.md."""
from __future__ import annotations
import importlib, json
from pathlib import Path

PROFILES = Path(__file__).resolve().parent / "profiles"

def names():
    return sorted(p.stem for p in PROFILES.glob("*.json"))

def load(series: str) -> dict:
    p = PROFILES / f"{series}.json"
    if not p.exists(): raise SystemExit(f"no profile {series}; have: {', '.join(names())}")
    prof = json.loads(p.read_text())
    side = PROFILES / "pipeline" / f"{series}.json"          # inputs, stages, runner, route (kept apart: see UNIFY.md "Done")
    return {**prof, **json.loads(side.read_text())} if side.exists() else prof

def run(series: str, root: Path):
    prof = load(series)
    mod, fn = prof["runner"].split(":")
    Path(root).mkdir(parents=True, exist_ok=True)
    (Path(root) / "profile.json").write_text(json.dumps(prof, indent=1, ensure_ascii=False))
    return getattr(importlib.import_module(mod), fn)(Path(root), prof)
