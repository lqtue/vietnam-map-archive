#!/usr/bin/env python3
"""Frozen corner signals (run 6) on the 1:25k Tonkin sheets. Rule: PLAN-100k.md, "Fresh test on the 1:25k"."""
import json, math
from pathlib import Path
import numpy as np
D = Path("work/indochine-25k")
win = json.loads((D / "corner-windows.json").read_text())["windows"]
prop = json.loads((D / "corner-proposals-v3.json").read_text())
chk = json.loads((D / "frames-checked.json").read_text())
auto = {}
for w in win:
    p = prop.get(str(w["i"]))
    auto.setdefault(w["sheet"], {})[w["corner"]] = None if p is None else np.array([p[0] + w["x0"], p[1] + w["y0"]], float)
def geom(P):
    L = lambda a, b: float(np.linalg.norm(P[a] - P[b]))
    t, b, l, r, d1, d2 = L("NW", "NE"), L("SW", "SE"), L("NW", "SW"), L("NE", "SE"), L("NW", "SE"), L("NE", "SW")
    rel = lambda x, y: abs(x - y) / ((x + y) / 2)
    return max(rel(t, b), rel(l, r), rel(d1, d2)), ((l + r) / 2) / ((t + b) / 2)
def km_ratio(v):
    if any(v.get(x) is None for x in ("W", "E", "S", "N")): return None
    lat = (v["S"] + v["N"]) / 2 * 0.9
    return ((v["N"] - v["S"]) * 0.9 * 110.574) / ((v["E"] - v["W"]) * 0.9 * 111.32 * math.cos(math.radians(lat)))
rows = {}
for sid, c in chk.items():
    A = auto.get(sid, {}); miss = [k for k in ("NW", "NE", "SE", "SW") if A.get(k) is None]
    err = {k: (None if A.get(k) is None else round(float(np.linalg.norm(A[k] - np.array(c[k], float))), 1)) for k in ("NW", "NE", "SE", "SW")}
    harm = bool(miss) or any(e > 12 for e in err.values() if e is not None)
    g = None if miss else geom(A)
    rows[sid] = {"slug": c["slug"], "harm": harm, "err_px": err, "g": g, "kr": km_ratio(c["values"])}
k = float(np.median([r["g"][1] / r["kr"] for r in rows.values() if r["g"] and r["kr"]]))
for r in rows.values():
    s = []
    if r["g"] is None: s.append("S3 corner missing")
    else:
        if r["g"][0] > .0045: s.append("S10 opposite sides")
        if r["kr"] and abs(r["g"][1] / (k * r["kr"]) - 1) > .01: s.append("S11b shape vs printed")
    r["signals"] = s; r["opp_pct"] = None if r["g"] is None else round(r["g"][0] * 100, 2)
    r["shape_dev_pct"] = None if r["g"] is None or not r["kr"] else round(abs(r["g"][1] / (k * r["kr"]) - 1) * 100, 2); del r["g"]
H = [r for r in rows.values() if r["harm"]]; O = [r for r in rows.values() if not r["harm"]]
out = {"sheets": len(rows), "harm": len(H), "k": round(k, 4),
       "bar1": {"caught": sum(bool(r["signals"]) for r in H), "of": len(H), "missed": [r["slug"] for r in H if not r["signals"]]},
       "bar2": {"false_flags": sum(bool(r["signals"]) for r in O), "of": len(O), "sheets": [r["slug"] for r in O if r["signals"]]},
       "bar3_unflagged_harm": [r["slug"] for r in H if not r["signals"]], "rows": rows}
(D / "flag25k.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=1))
for r in rows.values(): print(r["slug"], r["harm"], r["err_px"], r["opp_pct"], r["shape_dev_pct"], r["signals"])
