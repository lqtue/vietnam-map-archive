#!/usr/bin/env python3
"""Frozen corner signals (run 6) on 38 fresh L7014 sheets: false flags. Rule: PLAN-100k.md, "Fresh false-flag test on L7014"."""
import json, math, sys
from pathlib import Path
import numpy as np
from scipy.stats import beta
G = Path("/Users/airm1/Work/Projects/vietnam-map-archive/.claude/worktrees/l7014-gates"); E = G / "work/l7014-gates/edge-fresh"
sys.path.insert(0, str(G / "scripts/l7014")); sys.path.insert(0, str(G / "scripts/l7014_gates"))
import truth as T
F = json.loads((E / "finder-edge.json").read_text()); C = ("NW", "NE", "SE", "SW")
def geom(P):
    L = lambda a, b: float(np.linalg.norm(P[a] - P[b]))
    t, b, l, r, d1, d2 = L("NW", "NE"), L("SW", "SE"), L("NW", "SW"), L("NE", "SE"), L("NW", "SE"), L("NE", "SW")
    rel = lambda x, y: abs(x - y) / ((x + y) / 2)
    return max(rel(t, b), rel(l, r), rel(d1, d2)), ((l + r) / 2) / ((t + b) / 2)
rows = {}
for pdf in sorted(E.glob("pdf/*.pdf")):
    t = T.read(pdf)
    if t.get("why"): continue
    s = pdf.stem; fs = F.get(s, {}); cs = fs.get("corners") or {}; k = (fs.get("W") or t["W"]) / t["W"]
    A = {c: np.array(cs[c]["px"], float) for c in C if cs.get(c) and cs[c].get("ok")}
    err = {c: (float(np.hypot(*(A[c] - np.array(t["neatline_px"][c]) * k))) * t["mpp"] / k if c in A else None) for c in C}
    harm = any(v is None or v > 50 for v in err.values())
    lat = (t["xmp"]["ll_lat"] + t["xmp"]["ur_lat"]) / 2
    rows[s] = {"harm": harm, "err_m": {c: None if v is None else round(v, 1) for c, v in err.items()}, "g": geom(A) if len(A) == 4 else None, "lat": lat}
kk = float(np.median([r["g"][1] * math.cos(math.radians(r["lat"])) for r in rows.values() if r["g"] and r["lat"] is not None]))
for r in rows.values():
    s = []
    if r["g"] is None: s.append("S3")
    else:
        if r["g"][0] > .0045: s.append("S10")
        if r["lat"] is not None and abs(r["g"][1] * math.cos(math.radians(r["lat"])) / kk - 1) > .01: s.append("S11b")
        r["opp_pct"] = round(r["g"][0] * 100, 3); r["shape_dev_pct"] = None if r["lat"] is None else round(abs(r["g"][1] * math.cos(math.radians(r["lat"])) / kk - 1) * 100, 3)
    r["signals"] = s; del r["g"]
H = [k for k, r in rows.items() if r["harm"]]; O = [k for k, r in rows.items() if not r["harm"]]
ff = [k for k in O if rows[k]["signals"]]
out = {"sheets": len(rows), "harm": len(H), "harm_caught": [k for k in H if rows[k]["signals"]], "harm_missed": [k for k in H if not rows[k]["signals"]],
       "false_flags": len(ff), "of": len(O), "upper95": round(float(beta.ppf(.95, len(ff) + 1, len(O) - len(ff))), 3) if O else None,
       "false_flag_sheets": {k: rows[k] for k in ff},
       "opp_pct_max": max((r.get("opp_pct", 0) for r in rows.values()), default=None),
       "shape_dev_pct_max": max((r.get("shape_dev_pct") or 0 for r in rows.values()), default=None)}
Path("work/benchmark").mkdir(exist_ok=True)
Path("work/benchmark/flag-l7014.json").write_text(json.dumps({**out, "rows": rows}, indent=1))
print(json.dumps(out, indent=1))
