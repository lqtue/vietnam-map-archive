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


# ---- PACKAGE.md step 6: write annotation files for the placed sheets (files only; nothing goes to the site) ----
WRITE_VERSION = "0.1.0"


def write_files(run_root: Path, published: Path) -> dict:
    """One Allmaps annotation per placed sheet in <run>/annotations/<sheet>.json, built by scripts/lib/georef_annotation.py
    with a thin-plate spline (the site draws polynomial order 2 as order 1). Image id and size come from the published
    file of the same sheet in `published`. Loading any of them anywhere needs the person's yes; this writes files only."""
    import json, sys
    repo = Path(__file__).resolve().parents[3]
    sys.path.insert(0, str(repo / "scripts/lib"))
    import georef_annotation as GA
    run = Run(run_root)
    routing = json.loads((Path(run_root) / "routing.json").read_text())
    trial = {s["sheet"]: s for s in json.loads((repo / "work/indochine-100k/grid-trial-561-refined.json").read_text())["sheets"]}
    out_dir = Path(run_root) / "annotations"; out_dir.mkdir(exist_ok=True)
    same, differ, written = 0, [], 0
    for name, p in sorted(routing["placed"].items()):
        sid = p["sheet"]; pub = json.loads((Path(published) / f"{sid}.json").read_text())
        src = pub["items"][0]["target"]["source"]
        c = trial[sid]["corners"]
        ann = GA.annotation(src["id"], src["width"], src["height"], [(g["pixel"], g["lonlat"]) for g in p["gcps"]],
                            [c[k] for k in ("NW", "NE", "SE", "SW")], {"type": "thinPlateSpline"})
        f = out_dir / f"{sid}.json"; f.write_text(json.dumps(ann, ensure_ascii=False))
        run.add_output(f, "write", "writer", WRITE_VERSION); written += 1
        if ann["items"][0]["body"] == pub["items"][0]["body"]: same += 1
        else: differ.append(name)
    run.save()
    return {"written": written, "points_same_as_published": same, "points_differ": len(differ)}
