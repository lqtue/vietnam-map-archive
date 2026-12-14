#!/usr/bin/env python3
"""Flagger run 7 = run 6 with the S11b cut-off from nested CV (2%), frozen. Rule: PLAN-100k.md."""
import json, sys, contextlib, io
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
with contextlib.redirect_stdout(io.StringIO()):
    import flag4m2_561 as F4
F3 = F4.F3; names, over50, up = F3.names, F3.over50, F3.up
trial = {s["sheet"]: s for s in json.loads(Path("work/indochine-100k/grid-trial-561-refined.json").read_text())["sheets"]}
def fk(sid):
    f = trial[sid]["frame_km"]; f = f if isinstance(f, list) else eval(f)
    return (f[3] - f[2]) / (f[1] - f[0])          # height km / width km
std = [F3.G[s][1] / fk(s) for s in F3.G if abs(fk(s) - 50 / 37.5) < 1e-6]
k = float(np.median(std))
dev = {s: abs(F3.G[s][1] / (k * fk(s)) - 1) for s in F3.G}
sig = {s: [x for x in F4.sig[s] if x != "S11 frame shape"] + (["S11b shape vs record"] if dev[s] > .02 else []) for s in F4.sig}
harm, allnames = F3.harm, F3.allnames; other = allnames - harm
flagged = {names[s] for s in sig if sig[s]}
missed = sorted(harm - flagged); ff = sorted(other & flagged)
bad50 = sorted(n for n in allnames - flagged if n in over50)
by = lambda n: sig[[s for s in names if names[s] == n][0]]
out = {"k_px_ratio": round(k, 4), "flagged": len(flagged),
       "bar1_harm": {"caught": len(harm & flagged), "of": len(harm), "missed": {n: over50.get(n, "misfiled") for n in missed}, "verdict": "pass" if not missed else "FAIL"},
       "bar2_false_flags": {"n": len(ff), "of": len(other), "share": round(len(ff) / len(other), 3), "upper95": round(up(len(ff), len(other)), 3),
                            "verdict": "pass" if len(ff) <= .10 * len(other) else "FAIL", "sheets": {n: by(n) for n in ff}},
       "bar3_correctness": {"unflagged_over_50m": {n: over50[n] for n in bad50}, "verdict": "pass" if not bad50 else "FAIL"},
       "S11b_fires": sum("S11b shape vs record" in v for v in sig.values())}
Path("work/indochine-100k/flag7-561.json").write_text(json.dumps({**out, "per_sheet": {names[s]: sig[s] for s in sig}, "per_sheet_id": {s: sig[s] for s in sig}}, indent=1, ensure_ascii=False))
print(json.dumps(out, indent=1, ensure_ascii=False))
