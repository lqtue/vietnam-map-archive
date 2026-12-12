"""Packaged 2nd-edition run: place what the frozen flagger (run 7) leaves unflagged, route the rest to a person.
Stages call the existing scripts (from cached inputs) and record every input, output and gate. Rule: gates/route-561.md."""
from __future__ import annotations
import json, subprocess, sys
from pathlib import Path
from .record import Run

VERSION = "0.3.0"   # 0.2: stages through stage.py; 0.3: grid trial, corner refine and refined trial are stages too
REPO = Path(__file__).resolve().parents[3]                   # vma-indochine
MAIN = Path.home() / "Work/Projects/vietnam-map-archive"      # main checkout (cached sheet files, blind points)
W = REPO / "work/indochine-100k"
MISFILED = {"Kralanh (W)", "Kralanh (E)", "Banteai Srei (W)", "Banteai Srei (E)", "Khong (W)", "Ya Li (E)", "Ban Khana (W)"}


def _sh(cmd, cwd):
    r = subprocess.run([sys.executable, *cmd], cwd=cwd, capture_output=True, text=True)
    if r.returncode: raise RuntimeError(f"{cmd[0]} failed:\n{r.stderr[-2000:]}")


def run(root: Path) -> Run:
    """Run the stages and write routing.json. Inputs are cached outputs of earlier steps; nothing is fetched."""
    R = Run(root)
    for role, p in {"trial (automatic chain)": W / "grid-trial-561-refined.json",
                    "corners (automatic)": W / "corners-refined-all-561.json",
                    "catalogue cells": W / "grid-cells-561.json",
                    "tick accepts": MAIN / "work/indochine-100k/tick-v3-all/accepts.json",
                    "blind points": W / "blind-561/points.json"}.items():
        R.add_input(p, role)
    from . import stage
    roots = [REPO, MAIN]
    S = REPO / "scripts/indochine100k"
    stage.script(R, "grid-trial", "grid-trial-561", S / "grid_trial_561.py", MAIN,
                 [W / "grid-trial-561.json", W / "grid-trial-test-561.json"], roots)
    stage.script(R, "corners-refine", "refine-frozen", S / "corners_all_561.py", MAIN,
                 [W / "corners-refined-all-561.json"], roots, ["refine"])
    stage.script(R, "trial-refined", "trial-refined", S / "corners_all_561.py", MAIN,
                 [W / "grid-trial-561-refined.json", W / "corners-all-check-561.json"], roots, ["trial"])
    # upstream witnesses the flagger reads (tools/repro_561.py: each reproduced byte for byte, 13 Dec).
    # The margin reads (margin_read + diagram_read + diagram_cells) reproduce in content but not in bytes (key order),
    # so the flagger still reads that saved file.
    MW, PL, IX = MAIN / "work/indochine-100k", REPO / "scripts/placement", REPO / "scripts/indochine100k"
    TRAIN = str(MAIN / "work/ocr/.venv-train/bin/python")
    stage.script(R, "grid-ruler", "S6-grid-ruler", PL / "grid_ruler_561.py", REPO, [W / "grid-ruler-561.json"], roots)
    stage.script(R, "ticks", "tick-reader-v3", IX / "run_v3_all.py", MAIN, [MW / "tick-v3-all/accepts.json"], roots,
                 [str(MW / "tick-harvest-all"), str(MW / "tick-v3-all/accepts.json")], python=TRAIN,
                 env={"NN_WEIGHTS": str(MW / "tick-nn3/weights.pt")})
    for k in (0, 1):
        stage.script(R, f"relief-{k}", "relief-fit", IX / "grid_terrain_561.py", MAIN, [W / f"terrain-grid-561.part{k}.json"],
                     roots, ["fit", "--shard", str(k), "2"])
    VLM = str(MAIN / "work/ocr/.venv-local-vlm/bin/python")
    stage.script(R, "diagram-boxes", "diagram-box-reader+split", PL / "diagram_boxes_chain_561.py", REPO,
                 [W / "diagram-box-reads-561.json", W / "diagram-box-reads-561.presplit.json"], roots,
                 [str(REPO / "work/placement/inputs/margin-ids-561.json")], python=VLM)
    stage.script(R, "diagram-fit", "diagram-fit", PL / "diagram_fit_561.py", REPO, [W / "diagram-fit-561.json"], roots, ["fit"])
    stage.script(R, "margin-cell3", "misfile-check-3", PL / "margin_cell3_561.py", REPO, [W / "margin-cell3-561.json"], roots)
    stage.script(R, "flag", "flagger-run7", REPO / "scripts/placement/flag7_561.py", REPO, [W / "flag7-561.json"], roots)
    stage.script(R, "place", "automatic-chain", REPO / "scripts/indochine100k/automatic_rerun_561.py", MAIN,
                 [W / "automatic-rerun-561.json"], roots)
    flags = json.loads((W / "flag7-561.json").read_text())["per_sheet"]
    trial = {s["name"]: s for s in json.loads((W / "grid-trial-561-refined.json").read_text())["sheets"]}
    routing = {"placed": {n: {"sheet": trial[n]["sheet"], "gcps": trial[n]["gcps"]} for n, sig in flags.items() if not sig and n in trial},
               "to_person": {n: sig for n, sig in flags.items() if sig}}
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
    R.save()
    return R


def gate(routing: str, rerun: str) -> dict:
    ro = json.loads(Path(routing).read_text()); rr = json.loads(Path(rerun).read_text())
    placed, routed = set(ro["placed"]), set(ro["to_person"])
    far = {n: d for n, d in rr["2_all_sheets"]["list"]}
    a_bad = sorted(n for n in placed if n in far)
    b_bad = sorted(MISFILED - routed)
    d_bad = sorted(r[0] for r in rr["1_blind"]["changed"] if r[0] in placed and abs(r[1] - r[2]) > 5)
    reasons = {}
    for sig in ro["to_person"].values():
        for s in sig: reasons[s] = reasons.get(s, 0) + 1
    ok = not (a_bad or b_bad or d_bad)
    return {"placed": len(placed), "to_person": len(routed), "reasons": dict(sorted(reasons.items())),
            "a_placed_over_50m": a_bad, "b_misfiled_not_routed": b_bad, "d_blind_changed_over_5m": d_bad,
            "verdict": "pass" if ok else "fail"}
