"""Packaged 2nd-edition run: place what the frozen flagger (run 7) leaves unflagged, route the rest to a person.
Stages call the existing scripts (from cached inputs) and record every input, output and gate. Rule: gates/route-561.md."""
from __future__ import annotations
import json
from pathlib import Path
from . import reasons
from .record import Run

VERSION = "0.5.0"   # 0.2: stages through stage.py; 0.3: grid trial, corner refine and refined trial are stages too; 0.4: one reason vocabulary
from .paths import REPO, W
MISFILED = {"Kralanh (W)", "Kralanh (E)", "Banteai Srei (W)", "Banteai Srei (E)", "Khong (W)", "Ya Li (E)", "Ban Khana (W)"}


def run(root: Path) -> Run:
    """Old entry point (`vma-place run-561`): the one runner with this series' profile."""
    from . import pipeline, series
    return pipeline.run(root, series.load("indochine-100k-2nd"))


def route(R: Run, root: Path, profile: dict) -> None:
    """After the stages: flagger result -> routing.json, then the join and relief warnings. The pipeline saves the record."""
    flags = json.loads((W / "flag7-561.json").read_text())["per_sheet_id"]   # 0.5: keyed by sheet id (two sheets share a name)
    tname = profile.get("trial", "grid-trial-561-refined.json")      # the hand-list-free profile reads grid-trial-561-v2.json
    T = json.loads((W / tname).read_text())["sheets"]
    trial = {s["sheet"]: s for s in T}
    dup = {n for n in (s["name"] for s in T) if sum(t["name"] == n for t in T) > 1}
    key = {sid: (t["name"] if t["name"] not in dup else f'{t["name"]} [{sid[:8]}]') for sid, t in trial.items()}
    # a sheet the flagger leaves alone but whose frame rests on an unconfirmed hand list goes to a person (docs/research/hand-lists-561.md)
    held = {i: [trial[i]["needs_person"]] for i, sig in flags.items() if not sig and i in trial and trial[i].get("needs_person")}
    routing = {"placed": {key[i]: {"sheet": i, "gcps": trial[i]["gcps"], "how": reasons.how(None)} for i, sig in flags.items() if not sig and i in trial and i not in held},
               "to_person": {key.get(i, i): reasons.to_person(sig or held[i]) for i, sig in flags.items() if sig or i in held}}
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
    wout.write_text(json.dumps(Wn.run(W / tname, out, W, F3.harm), indent=1, ensure_ascii=False))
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
