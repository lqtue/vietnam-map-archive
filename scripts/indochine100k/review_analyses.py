#!/usr/bin/env python3
"""Three post-hoc analyses asked by the draft 7.1 mock review. Rule: docs/research/review-analyses-2026-12-10.md.
    python3 review_analyses.py   -> work/indochine-100k/review-analyses.json"""
import glob, json, math, sys
from pathlib import Path
import numpy as np
from pyproj import Transformer
HERE = Path(__file__).resolve(); sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE.parents[1] / "indochine25k"))
import blind_561 as B
W = HERE.parents[2] / "work/indochine-100k"
out = {}

# ---------- 1. pull toward the view ----------
def points_of(mod, adapt=None):
    if adapt: adapt()
    P = B.load_points(); shifts = {k: (e, n) for k, e, n in P["shifts"]}       # last stored shift per key wins
    rows = []
    for sid, v in P["sheets"].items():
        if len(v["pairs"]) < 2: continue
        lat, lon = np.array([p["modern"] for p in v["pairs"]], float).T
        at = B.warp(B.published(sid))([p["pixel"] for p in v["pairs"]])
        e = (lon - at[:, 0]) * 111320 * np.cos(np.radians(lat)); n = (lat - at[:, 1]) * 110574
        for p, de, dn in zip(v["pairs"], e, n):
            s = shifts.get(f"{sid}:{p['slot']}")
            if s: rows.append((sid, de, dn, s[0], s[1]))
    return rows

def centred(rows):
    m = np.median([[r[1], r[2]] for r in rows], axis=0)
    return [(a, b - m[0], c - m[1], e, f) for a, b, c, e, f in rows]

def slope(rows, seed=1210, n=5000):
    sid = np.array([r[0] for r in rows]); d = np.array([[r[1], r[2]] for r in rows]); s = np.array([[r[3], r[4]] for r in rows], float)
    b = lambda idx: float((d[idx] * s[idx]).sum() / (s[idx] ** 2).sum())
    u = np.unique(sid); rng = np.random.default_rng(seed); bs = []
    groups = {k: np.where(sid == k)[0] for k in u}
    for _ in range(n):
        pick = rng.choice(u, len(u)); bs.append(b(np.concatenate([groups[k] for k in pick])))
    lo, hi = np.percentile(bs, [2.5, 97.5])
    proj = (d * s).sum(1) / np.linalg.norm(s, axis=1)
    return {"points": len(rows), "sheets": len(u), "b": round(b(np.arange(len(rows))), 3), "interval": [round(lo, 3), round(hi, 3)],
            "median_projection_m": round(float(np.median(proj))), "mean_shift_m": round(float(np.linalg.norm(s, axis=1).mean()))}

def reading(r):
    lo, hi = r["interval"]
    if lo > 0: return "material pull" if r["b"] >= .10 else "pull, under 0.10"
    if -.05 <= lo and hi <= .05: return "no material pull"
    return "not resolved"

import importlib
tests = {}
tests["2nd edition (base = tested placement)"] = points_of(B)
importlib.reload(B); import grid_test_325 as G; G.B = B
tests["1st edition (base = unshifted)"] = points_of(B, G.adapt)
importlib.reload(B); import blind_25k as K; K.B = B
try:
    K.adapt()
except Exception as ex:
    print("25k adapt", ex)
tests["1:25k (base = unshifted A)"] = points_of(B)
pull = {k: slope(centred(v)) for k, v in tests.items()}
pull["all three (each test centred)"] = slope([r for v in tests.values() for r in centred(v)])
for v in pull.values(): v["reading"] = reading(v)
out["1_view_pull"] = pull

# ---------- 2. 2nd edition without the relief pool ----------
importlib.reload(B)
sys.path.insert(0, str(HERE.parent))
import grid_terrain_read_561 as T
old = {r["sheet"]: r for r in json.load(open(W / "terrain-pool-read-561.json"))["rows"]}
new = {}
for f in sorted(glob.glob(str(W / "terrain-grid-561.part*.json"))):
    for r in json.load(open(f)): new[r["sheet"]] = r
pool = {i for i, r in new.items() if "error" not in r and old[i]["accepted"] and r["accepted"] and T.frame_fits(i)}
P = B.load_points(); before = B.old(); sc = []
for sid in B.queue(P):
    v = P["sheets"].get(sid)
    if not v or len(v["pairs"]) < 2: continue
    m, _ = B.misses(sid, v["pairs"], before); sc.append((v["name"], sid in pool, float(np.median(m))))
def summ(x, seed=561):
    x = np.array(x); rng = np.random.default_rng(seed); bt = np.median(rng.choice(x, (10000, len(x))), axis=1)
    return {"sheets": len(x), "median_m": round(float(np.median(x))), "interval_m": [round(v) for v in np.percentile(bt, [2.5, 97.5])],
            "over_600": int((x > 600).sum())}
out["2_pool"] = {"pool_size": len(pool), "in_pool": summ([m for _, p, m in sc if p]), "outside_pool": summ([m for _, p, m in sc if not p]),
                 "all": summ([m for _, _, m in sc]), "in_pool_names": [n for n, p, _ in sc if p]}

# ---------- 3. Clarke 1880 read as WGS 84, datum fixed at the Mirador ----------
c2x = Transformer.from_crs("+proj=longlat +ellps=clrk80ign +no_defs", "+proj=geocent +ellps=clrk80ign +no_defs", always_xy=True)
w2x = Transformer.from_crs("+proj=longlat +ellps=WGS84 +no_defs", "+proj=geocent +ellps=WGS84 +no_defs", always_xy=True)
x2w = Transformer.from_crs("+proj=geocent +ellps=WGS84 +no_defs", "+proj=longlat +ellps=WGS84 +no_defs", always_xy=True)
LAT0, LON0 = 21.0325, 105.8397
far = {r["name"] for r in json.load(open(W / "origin-pattern-561.json"))["far_sheets"]}
acc = [r for r in new.values() if "error" not in r and r["accepted"] and r["name"] not in far]
def dist_km(lat, lon):
    p1, p2, dl = map(math.radians, (LAT0, lat, lon - LON0))
    return 6371 * math.acos(min(1, math.sin(p1) * math.sin(p2) + math.cos(p1) * math.cos(p2) * math.cos(dl)))
def field(h0):
    X0 = np.array(c2x.transform(LON0, LAT0, 0.0)); Xw = np.array(w2x.transform(LON0, LAT0, h0)); Tt = Xw - X0
    res = []
    for r in acc:
        lat, lon = r["centre_lat"], r["centre_lon"]
        X = np.array(c2x.transform(lon, lat, 0.0)) + Tt
        lo, la, _ = x2w.transform(*X)
        e = (lo - lon) * 111320 * math.cos(math.radians(lat)); n = (la - lat) * 110574
        res.append((dist_km(lat, lon), e, n, r["east_m"], r["north_m"]))
    a = np.array(res)
    k = lambda y: float(np.polyfit(a[:, 0] / 100, y / 30.87, 1)[0])     # arc-seconds per 100 km (1" ~ 30.87 m)
    return {"h0_m": h0, "sheets": len(a), "pred_east_m_p5_p50_p95": [round(float(v), 1) for v in np.percentile(a[:, 1], [5, 50, 95])],
            "pred_north_m_p5_p50_p95": [round(float(v), 1) for v in np.percentile(a[:, 2], [5, 50, 95])],
            "pred_slope_as_per_100km": {"east": round(k(a[:, 1]), 3), "north": round(k(a[:, 2]), 3)},
            "measured_slope_as_per_100km": {"east": round(k(a[:, 3]), 3), "north": round(k(a[:, 4]), 3)}}
f = [field(h) for h in (0.0, -30.0, 30.0)]
ns = f[0]["pred_slope_as_per_100km"]["north"]
out["3_ellipsoid"] = {"fields": f, "reading": "explains the north trend" if .27 <= ns <= .52 else "does not explain it" if abs(ns) < .14 else "partly"}
(W / "review-analyses.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
print(json.dumps(out, indent=1, ensure_ascii=False))
