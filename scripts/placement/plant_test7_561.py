#!/usr/bin/env python3
"""Frozen flagger (run 7) on planted faults. Rule: PLAN-100k.md, "Frozen test: planted faults". Writes plant-test7-561.json."""
import json, math, sys, contextlib, io
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy.stats import beta
sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parents[1] / "indochine100k"))
with contextlib.redirect_stdout(io.StringIO()):
    import flag7_561 as F5
    F4 = F5.F4
from tick_score_v2 import accept_v2
F3 = F4.F3; names, corners = F3.names, F3.corners
D = Path("/Users/airm1/Work/Projects/vietnam-map-archive/work/indochine-100k/tick-v3-all")
ent = json.loads((D / "entries.json").read_text()); meta = json.loads((D / "accepts.json").read_text())
units = defaultdict(list)
for c, m in meta.items():
    if c in ent: units[(m["map_id"], m["axis"], round(m["target"], 1))].append(c)
byax = defaultdict(list)
for (mid, ax, v), cs in units.items(): byax[(mid, ax)].append((v, cs))
acc = lambda cs, v: any(accept_v2(ent[c], v, 3.0, -1.0, whole=False) for c in cs)
up = lambda x, n: 1.0 if x >= n else float(beta.ppf(.95, x + 1, n - x))
trial = {s["sheet"]: s for s in json.loads(Path("work/indochine-100k/grid-trial-561-refined.json").read_text())["sheets"]}

def s12_planted(sid, ax, d):
    U = byax.get((sid, ax), []); other = "latitude" if ax == "longitude" else "longitude"
    if len(U) < 2 or not any(acc(cs, v) for v, cs in byax.get((sid, other), [])): return False
    return not any(acc(cs, round(v + d, 1)) for v, cs in U)

def geom(P):
    L = lambda a, b: float(np.linalg.norm(P[a] - P[b]))
    t, b, l, r, d1, d2 = L("NW", "NE"), L("SW", "SE"), L("NW", "SW"), L("NE", "SE"), L("NW", "SE"), L("NE", "SW")
    rel = lambda x, y: abs(x - y) / ((x + y) / 2)
    return max(rel(t, b), rel(l, r), rel(d1, d2)), ((l + r) / 2) / ((t + b) / 2)

base = [sid for sid in corners if names[sid] in F3.allnames - F3.harm]
p1 = {"plants": 0, "caught": 0, "by": defaultdict(int), "missed_sheets": defaultdict(list)}
p2 = {px: {"plants": 0, "caught": 0} for px in (15, 30, 50)}
for sid in base:
    pre = bool(F5.sig[sid]); c3 = F3.F2.cell3.get(names[sid]) or {}
    g = trial[sid]["gcps"]; g = g if isinstance(g, list) else eval(g)
    lat = float(np.mean([p["lonlat"][1] for p in g]))
    dlon = round(37.5 / (0.9 * 111.32 * math.cos(math.radians(lat))), 1)
    for ax, d in (("longitude", dlon), ("longitude", -dlon), ("latitude", .5), ("latitude", -.5)):
        why = []
        if pre: why.append("existing")
        if "pred" in c3: why.append("S7")
        if s12_planted(sid, ax, d): why.append("S12")
        p1["plants"] += 1; p1["caught"] += bool(why)
        for w in why: p1["by"][w] += 1
        if not why: p1["missed_sheets"][names[sid]].append(f"{ax} {d:+}")
    P0 = {k: np.array(v["px"], float) for k, v in corners[sid].items()}
    ctr = np.mean(list(P0.values()), axis=0)
    for px in (15, 30, 50):
        for c in P0:
            P = dict(P0); u = (P0[c] - ctr) / np.linalg.norm(P0[c] - ctr); P[c] = P0[c] + px * u
            s10, shape = geom(P)
            hit = pre or s10 > .0045 or abs(shape / (F5.k * F5.fk(sid)) - 1) > .02
            p2[px]["plants"] += 1; p2[px]["caught"] += hit
n, k = p1["plants"], p1["plants"] - p1["caught"]
out = {"sheets": len(base),
       "P1_misfiled": {"plants": n, "caught": p1["caught"], "share": round(p1["caught"] / n, 3), "miss_upper95": round(up(k, n), 3),
                       "by_signal": dict(p1["by"]), "verdict": "pass" if p1["caught"] >= .9 * n else "FAIL",
                       "sheets_with_a_miss": len(p1["missed_sheets"])},
       "P2_corner_slip": {px: {**v, "share": round(v["caught"] / v["plants"], 3)} for px, v in p2.items()},
       "P2_verdict_50px": "pass" if p2[50]["caught"] >= .9 * p2[50]["plants"] else "FAIL"}
Path("work/indochine-100k/plant-test7-561.json").write_text(json.dumps({**out, "missed": dict(p1["missed_sheets"])}, indent=1, ensure_ascii=False))
print(json.dumps(out, indent=1, ensure_ascii=False))
