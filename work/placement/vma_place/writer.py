"""The refusing writer. It writes nothing to the site itself yet: it decides whether a publish package may be written,
and says why not. (Retro, 8 Dec: a fixed corner finder never reached the publish files; this check would have refused.)

Refuses unless: every output in the package was made by a component whose gate passed, and by a version not older than
the newest version of that component that passed; every gate the package depends on passed; a rollback snapshot path is
given and exists."""
from __future__ import annotations
from pathlib import Path
from .record import Run, sha256


def _v(s: str) -> tuple:
    return tuple(int(x) for x in s.split("."))


def check(run: Run, package: list[Path], needs_gates: list[str], rollback: Path | None) -> list[str]:
    why = []
    passed = {}
    for g in run.m["gates"].values():
        if g["result"].get("verdict") == "pass":
            c = g["component"]
            if c not in passed or _v(g["version"]) > _v(passed[c]):
                passed[c] = g["version"]
    for name in needs_gates:
        g = run.m["gates"].get(name)
        if not g:
            why.append(f"gate never run: {name}")
        elif g["result"].get("verdict") != "pass":
            why.append(f"gate did not pass: {name} ({g['result'].get('verdict')})")
    for p in package:
        o = run.m["outputs"].get(str(p))
        if not o:
            why.append(f"not made inside this run: {p}")
            continue
        if sha256(Path(p)) != o["sha256"]:
            why.append(f"changed after it was made: {p}")
        c, v = o["component"], o["version"]
        if c not in passed:
            why.append(f"{p}: made by {c} {v}, which never passed its gate")
        elif _v(v) < _v(passed[c]):
            why.append(f"{p}: made by {c} {v}, older than the version that passed ({passed[c]})")
    if not rollback or not Path(rollback).exists():
        why.append("no rollback snapshot of the live rows")
    return why
