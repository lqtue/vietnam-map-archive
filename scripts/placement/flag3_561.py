#!/usr/bin/env python3
"""Flagger run 3, 2nd edition (development). Rule: work/placement/PLAN-100k.md, "Flagger run 3" (committed before
running). Run-2 signals plus S10 opposite sides and S11 frame shape. Writes work/indochine-100k/flag3-561.json."""
import json, sys, contextlib, io
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
with contextlib.redirect_stdout(io.StringIO()):
    import flag2_561 as F2
F1 = F2.F1; names, corners, label, over50, up = F2.names, F2.corners, F2.label, F2.over50, F2.up
W = Path("work/indochine-100k")

def geom(sid):
    P = {k: np.array(v["px"], float) for k, v in corners[sid].items()}
    L = lambda a, b: float(np.linalg.norm(P[a] - P[b]))
    t, b, l, r, d1, d2 = L("NW", "NE"), L("SW", "SE"), L("NW", "SW"), L("NE", "SE"), L("NW", "SE"), L("NE", "SW")
    rel = lambda x, y: abs(x - y) / ((x + y) / 2)
    return max(rel(t, b), rel(l, r), rel(d1, d2)), ((l + r) / 2) / ((t + b) / 2)

G = {sid: geom(sid) for sid in corners}
med = float(np.median([g[1] for g in G.values()]))
sig = {}
for sid in corners:
    st = list(F2.sig[sid])
    if G[sid][0] > 0.0045: st.append("S10 opposite sides")
    if abs(G[sid][1] / med - 1) > 0.01: st.append("S11 frame shape")
    sig[sid] = st

allnames = set(names.values())
moved = {n for n, why in label.items() if any("MOVED" in w for w in why)} & allnames
harm = moved | (set(over50) & allnames)
flagged = {names[s] for s in sig if sig[s]}
other = allnames - harm
missed = sorted(harm - flagged); ff = sorted(other & flagged)
bad50 = sorted(n for n in allnames - flagged if n in over50)
hand = set(label) & allnames
out = {
    "sheets": len(allnames), "flagged": len(flagged), "harm": len(harm), "median_shape": round(med, 4),
    "bar1_harm": {"caught": len(harm & flagged), "of": len(harm), "missed": {n: over50.get(n, "misfiled") for n in missed},
                  "miss_rate_upper95": round(up(len(missed), len(harm)), 3), "verdict": "pass" if not missed else "FAIL"},
    "bar2_false_flags": {"n": len(ff), "of": len(other), "share": round(len(ff) / len(other), 3), "upper95": round(up(len(ff), len(other)), 3),
                         "verdict": "pass" if len(ff) <= .10 * len(other) else "FAIL",
                         "sheets": {n: sig[[s for s in names if names[s] == n][0]] for n in ff}},
    "bar3_correctness": {"unflagged_over_50m": {n: over50[n] for n in bad50}, "verdict": "pass" if not bad50 else "FAIL"},
    "hand_lists_caught": f"{len(hand & flagged)} of {len(hand)}",
    "signal_counts": {k: sum(k in v for v in sig.values()) for k in ("S3 corner declined", "S6 grid ruler", "S7 catalogue mismatch",
                      "S8 scan cut", "S9 whole sheet", "S10 opposite sides", "S11 frame shape")},
    "harm_caught_by": {n: sig[[s for s in names if names[s] == n][0]] for n in sorted(harm & flagged)},
}
(W / "flag3-561.json").write_text(json.dumps({**out, "per_sheet": {names[s]: sig[s] for s in sig}}, indent=1, ensure_ascii=False))
print(json.dumps(out, indent=1, ensure_ascii=False))
