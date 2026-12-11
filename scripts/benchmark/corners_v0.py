#!/usr/bin/env python3
"""Placement benchmark v0, frame corners. Rule: docs/research/placement-benchmark-v0.md.
python3 scripts/benchmark/corners_v0.py   (needs GDAL; reads the l7014-gates worktree and the D2 results)"""
import json, sys
from pathlib import Path
import numpy as np
from scipy.stats import beta
G = Path("/Users/airm1/Work/Projects/vietnam-map-archive/.claude/worktrees/l7014-gates")
E = G / "work/l7014-gates/edge-fresh"
sys.path.insert(0, str(G / "scripts/l7014")); sys.path.insert(0, str(G / "scripts/l7014_gates"))
import truth as T
OUT = Path(__file__).resolve().parents[2] / "work/benchmark/corners-v0.json"
C = ("NW", "NE", "SE", "SW")

def ci(k, n):
    return [round(float(beta.ppf(.025, k, n - k + 1)) if k else 0.0, 3), round(float(beta.ppf(.975, k + 1, n - k)) if k < n else 1.0, 3)]

def upper(k, n):
    return round(float(beta.ppf(.95, k + 1, n - k)), 3) if n else None     # one-sided 95%

truth = {}
for pdf in sorted(E.glob("pdf/*.pdf")):
    t = T.read(pdf)
    if not t.get("why"): truth[pdf.stem] = t
res = {"D1_truth_sheets": len(truth)}

for meth, f in (("M1 whole-edge", "finder-edge.json"), ("M1 centre-corner", "finder-centre.json")):
    F = json.loads((E / f).read_text()); errs, wrong, total, full = [], 0, 0, 0
    for s, t in truth.items():
        total += 4; fs = F.get(s, {}); cs = fs.get("corners") or {}
        ok_sheet = fs.get("result", "ok") == "ok" and fs.get("ok", True) is not False
        good = 0
        k = (fs.get("W") or t["W"]) / t["W"]           # the finder may read the raster at another size than GDAL's default
        for c in C:
            a = cs.get(c)
            if not (ok_sheet and a and a.get("ok")): continue
            d_px = float(np.hypot(*(np.array(a["px"]) - np.array(t["neatline_px"][c]) * k))); d_m = d_px * t["mpp"] / k
            errs.append((d_px, d_m)); wrong += d_m > 50; good += d_m <= 50
        full += good == 4
    n = len(errs); px = np.array([e[0] for e in errs]) if n else np.array([np.nan]); m = np.array([e[1] for e in errs]) if n else px
    res[f"D1 {meth}"] = {"corners": total, "answered": n, "coverage": round(n / total, 3), "coverage_ci": ci(n, total),
                         "wrong": int(wrong), "wrong_rate_upper95": upper(int(wrong), n),
                         "median_px": round(float(np.median(px)), 2), "p90_px": round(float(np.percentile(px, 90)), 2),
                         "median_m": round(float(np.median(m)), 1), "p90_m": round(float(np.percentile(m, 90)), 1),
                         "sheets_all4_right": full, "sheets": len(truth)}
# D2 from edge-finder-561.md (10 Dec): 77 clicked corners on 20 sheets
res["D2 M1 refined"] = {"corners": 77, "answered": 77, "coverage_ci": ci(77, 77), "wrong": 1, "wrong_rate_upper95": upper(1, 77),
                        "median_px": 0.9, "source": "edge-finder-561.md table (accepted-corner medians on MapEdge's 40; all-77 median 1.0)"}
res["D2 M2 MapEdge"] = {"corners": 77, "answered": 40, "coverage_ci": ci(40, 77), "wrong": 0, "wrong_rate_upper95": upper(0, 40),
                        "median_px": 2.0, "source": "edge-finder-561.md, accepted without the point limit"}
OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))
