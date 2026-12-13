"""Packaged 2nd-edition run: place what the frozen flagger (run 7) leaves unflagged, route the rest to a person.
Stages call the existing scripts (from cached inputs) and record every input, output and gate. Rule: gates/route-561.md."""
from __future__ import annotations
import json, subprocess, sys
from pathlib import Path
from . import reasons
from .record import Run

VERSION = "0.4.0"   # 0.2: stages through stage.py; 0.3: grid trial, corner refine and refined trial are stages too; 0.4: one reason vocabulary
from .paths import MAIN, REPO, W
MISFILED = {"Kralanh (W)", "Kralanh (E)", "Banteai Srei (W)", "Banteai Srei (E)", "Khong (W)", "Ya Li (E)", "Ban Khana (W)"}


def _sh(cmd, cwd):
    r = subprocess.run([sys.executable, *cmd], cwd=cwd, capture_output=True, text=True)
    if r.returncode: raise RuntimeError(f"{cmd[0]} failed:\n{r.stderr[-2000:]}")


def run(root: Path) -> Run:
    """Old entry point (`vma-place run-561`): the one runner with this series' profile."""
    from . import pipeline, series
    return pipeline.run(root, series.load("indochine-100k-2nd"))


def route(R: Run, root: Path, profile: dict) -> None:
    """After the stages: flagger result -> routing.json, then the join and relief warnings. The pipeline saves the record."""
    flags = json.loads((W / "flag7-561.json").read_text())["per_sheet"]
    trial = {s["name"]: s for s in json.loads((W / "grid-trial-561-refined.json").read_text())["sheets"]}
    routing = {"placed": {n: {"sheet": trial[n]["sheet"], "gcps": trial[n]["gcps"], "how": reasons.how(None)} for n, sig in flags.items() if not sig and n in trial},
               "to_person": {n: reasons.to_person(sig) for n, sig in flags.items() if sig}}
    out = Path(root) / "routing.json"; out.write_text(json.dumps(routing, indent=1, ensure_ascii=False))
    R.add_output(out, "route", "route-561", VERSION)
    # steps 5 and 6: join check and relief check, warnings only (rule: gates/warnings-561.md); labels used only to score the test
    import sys, contextlib, io
    from . import warnings_561 as Wn
    sys.path.insert(0, str(REPO / "scripts/placement"))
    with contextlib.redirect_stdout(io.StringIO()):
        import flag3_561 as F3
    for f in sorted(W.glob("terrain-grid-561.part*.json")): R.add_input(f, "relief fits")
    wout = Path(root) / "warnings.json"
    wout.write_text(json.dumps(Wn.run(W / "grid-trial-561-refined.json", out, W, F3.harm), indent=1, ensure_ascii=False))
    R.add_output(wout, "warn", "warnings-561", VERSION)


def gate(routing: str, rerun: str) -> dict:
    ro = json.loads(Path(routing).read_text()); rr = json.loads(Path(rerun).read_text())
    placed, routed = set(ro["placed"]), set(ro["to_person"])
    far = {n: d for n, d in rr["2_all_sheets"]["list"]}
    a_bad = sorted(n for n in placed if n in far)
    b_bad = sorted(MISFILED - routed)
    d_bad = sorted(r[0] for r in rr["1_blind"]["changed"] if r[0] in placed and abs(r[1] - r[2]) > 5)
    counts = {}
    for e in ro["to_person"].values():
        for s in e["signals"]: counts[s] = counts.get(s, 0) + 1
    ok = not (a_bad or b_bad or d_bad)
    return {"placed": len(placed), "to_person": len(routed), "reasons": dict(sorted(counts.items())),
            "a_placed_over_50m": a_bad, "b_misfiled_not_routed": b_bad, "d_blind_changed_over_5m": d_bad,
            "verdict": "pass" if ok else "fail"}
