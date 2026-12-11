#!/usr/bin/env python3
"""What the human steps bought on the 2nd edition. Rule: docs/research/automatic-rerun-561.md.
Run from the main checkout:  python3 <worktree>/scripts/indochine100k/automatic_rerun_561.py"""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve(); sys.path.insert(0, str(HERE.parent))
import blind_561 as B
W = HERE.parents[2] / "work/indochine-100k"
REF = {s["sheet"]: s for s in json.loads((W / "grid-trial-561-refined.json").read_text())["sheets"]}

def ann_b(sid):
    s = REF[sid]
    feats = [{"type": "Feature", "properties": {"resourceCoords": g["pixel"]}, "geometry": {"type": "Point", "coordinates": g["lonlat"]}}
             for g in s["gcps"]]
    return {"items": [{"body": {"features": feats, "transformation": {"type": "thinPlateSpline"}}}]}

def sheet_err(ann, pairs):
    lat, lon = np.array([p["modern"] for p in pairs], float).T
    at = B.warp(ann)([p["pixel"] for p in pairs])
    return float(np.median(B.metres(at, lat, lon)))

def boot(x, seed=1210):
    x = np.array(x); b = np.median(np.random.default_rng(seed).choice(x, (10000, len(x))), axis=1)
    return [round(float(v)) for v in np.percentile(b, [2.5, 97.5])]

P = B.load_points(); out = {}
rows = []
for sid in B.queue(P):
    v = P["sheets"].get(sid)
    if not v or len(v["pairs"]) < 2: continue
    a, b = sheet_err(B.published(sid), v["pairs"]), sheet_err(ann_b(sid), v["pairs"])
    rows.append((v["name"], round(a), round(b)))
A = [r[1] for r in rows]; Bv = [r[2] for r in rows]
out["1_blind"] = {"sheets": len(rows), "A_median": round(float(np.median(A))), "A_interval": boot(A), "A_over_600": sum(x > 600 for x in A),
                  "B_median": round(float(np.median(Bv))), "B_interval": boot(Bv), "B_over_600": sum(x > 600 for x in Bv),
                  "changed": [r for r in rows if abs(r[1] - r[2]) > 1]}
# 2: all sheets, A vs B at corners and centre (A's own pixels)
diffs = []
for sid in REF:
    f = W / "publish-561/ready" / f"{sid}.json"
    if not f.exists(): continue
    ann = json.loads(f.read_text()); body = ann.get("items", [ann])[0]["body"]
    px = np.array([g["properties"]["resourceCoords"] for g in body["features"]], float)
    q = np.vstack([px, px.mean(0)])
    la, lb = B.warp(ann)(q), B.warp(ann_b(sid))(q)
    d = np.hypot((la[:, 0] - lb[:, 0]) * 111320 * np.cos(np.radians(la[:, 1])), (la[:, 1] - lb[:, 1]) * 110574)
    diffs.append((REF[sid]["name"], round(float(d.max()))))
big = sorted([d for d in diffs if d[1] > 50], key=lambda x: -x[1])
out["2_all_sheets"] = {"compared": len(diffs), "over_50m": len(big), "median_of_those": round(float(np.median([d[1] for d in big]))) if big else 0,
                       "max": big[0] if big else None, "list": big}
(W / "automatic-rerun-561.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
print(json.dumps(out, indent=1, ensure_ascii=False))
