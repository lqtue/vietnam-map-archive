#!/usr/bin/env python3
"""Round-3 post-hoc analyses. Rule: docs/research/review-analyses-2026-12-10.md (round-3 part).
    python3 review_analyses_r3.py   (run from the main checkout)"""
import importlib, json, sys
from pathlib import Path
import numpy as np
from scipy.stats import beta
HERE = Path(__file__).resolve(); sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE.parents[1] / "indochine25k"))
import blind_561 as B
W = HERE.parents[2] / "work/indochine-100k"

def sheets(shift=None):
    P = B.load_points(); out = []; left = 0
    for sid in B.queue(P):
        v = P["sheets"].get(sid)
        if not v: continue
        if len(v["pairs"]) < 2:
            left += v.get("done", False); continue
        lat, lon = np.array([p["modern"] for p in v["pairs"]], float).T
        at = B.warp(B.published(sid))([p["pixel"] for p in v["pairs"]])
        e = (lon - at[:, 0]) * 111320 * np.cos(np.radians(lat)); n = (lat - at[:, 1]) * 110574
        if shift: e, n = e - shift[0], n - shift[1]
        out.append((v["name"], len(e), float(np.median(np.hypot(e, n)))))
    rep = []
    for r in P.get("repeat_done", []):
        sid, i = r["of"]; a = P["sheets"][sid]["pairs"][i]["modern"]
        rep.append(float(B.metres(np.array([[a[1], a[0]]]), r["modern"][0], r["modern"][1])[0]))
    return out, left, rep

def boot(x, seed=1210):
    x = np.array(x, float); rng = np.random.default_rng(seed)
    b = np.median(rng.choice(x, (10000, len(x))), axis=1)
    return [round(float(v)) if np.isfinite(v) else "inf" for v in np.percentile(b, [2.5, 97.5])]

def report(rows, left, rep):
    m = [r[2] for r in rows]; n = len(m)
    worst = m + [np.inf] * left
    three = [r[2] for r in rows if r[1] >= 3]
    k = int(np.floor(0.9 * (n + 1)))
    out = {"scored": n, "unscorable": left,
           "4_worst_case": {"sheets": len(worst), "median_m": round(float(np.median(worst))), "interval_m": boot(worst)},
           "5_three_point_sheets": {"sheets": len(three), "median_m": round(float(np.median(three))), "interval_m": boot(three),
                                    "over_600": int((np.array(three) > 600).sum()), "two_point_sheets": [r[0] for r in rows if r[1] < 3]},
           "7_prediction": {"k": k, "coverage": round(k / (n + 1), 3), "bound_m": round(sorted(m)[k - 1])}}
    if rep:
        g = int(sum(d > 500 for d in rep)); r_ = len(rep)
        out["6_repeats"] = {"points": r_, "over_500m": g, "exact_95": [round(float(beta.ppf(.025, g, r_ - g + 1)) if g else 0, 3),
                            round(float(beta.ppf(.975, g + 1, r_ - g)), 3)], "distances_m": [round(d) for d in sorted(rep)]}
    return out

res = {}
res["2nd edition"] = report(*sheets())
importlib.reload(B); import grid_test_325 as G; G.B = B; G.adapt()
res["1st edition"] = report(*sheets(G.SHIFT))
importlib.reload(B); import blind_25k as K; K.B = B; K.adapt()
res["1:25k"] = report(*sheets(K.SHIFT))
(W / "review-analyses-r3.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
print(json.dumps(res, indent=1, ensure_ascii=False))
