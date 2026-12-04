"""Does a neighbour's offset predict a sheet's offset better than the one shared shift? Exploratory, 4 Dec 2026.
Uses accepted terrain fits (terrain-pool-read-561.json). Neighbours = placed sheets sharing an edge. Prediction = median of the
neighbours' terrain fits; baseline = the pooled median. Same witness on both sides; sheets without terrain are not tested.
Run from the main checkout root. Writes <worktree>/work/indochine-100k/neighbour-test-561.json."""
import glob, json, math
from pathlib import Path
import numpy as np
W = Path(__file__).resolve().parents[2] / "work/indochine-100k"
S = {}
for f in glob.glob("work/indochine-100k/*-*-*-*-*.json"):
    d = json.load(open(f))
    if isinstance(d, dict) and "wgs84" in d and "corners" in d: S[d["id"]] = d
def box(d):
    lo, la = zip(*(d["wgs84"][c] for c in ("NW", "NE", "SE", "SW")))
    return min(lo), max(lo), min(la), max(la)
def adj(a, b):   # touch within 0.03 degrees on one axis, overlap more than half on the other
    x0, x1, y0, y1 = box(S[a]); u0, u1, v0, v1 = box(S[b])
    ox, oy = min(x1, u1) - max(x0, u0), min(y1, v1) - max(y0, v0)
    return (abs(ox) < 0.03 and oy > 0.5 * min(y1 - y0, v1 - v0)) or (abs(oy) < 0.03 and ox > 0.5 * min(x1 - x0, u1 - u0))
pool = json.loads((W / "terrain-pool-read-561.json").read_text())
ME, MN = pool["summary"]["pooled_all_accepted"]["east_m"][0], pool["summary"]["pooled_all_accepted"]["north_m"][0]
R = {r["sheet"]: r for r in pool["rows"] if r["accepted"]}
rows = []
for s, r in R.items():
    n = [t for t in R if t != s and adj(s, t)]
    if not n: continue
    pe, pn = (float(np.median([R[t][k] for t in n])) for k in ("east_m", "north_m"))
    rows.append({"sheet": s, "name": r["name"], "neighbours": len(n), "shared_miss_m": round(math.hypot(r["east_m"] - ME, r["north_m"] - MN)),
                 "neighbour_miss_m": round(math.hypot(r["east_m"] - pe, r["north_m"] - pn)),
                 "outlier": max(abs(r["east_m"] - ME), abs(r["north_m"] - MN)) > 250})
def stat(v):
    a, b = [x["shared_miss_m"] for x in v], [x["neighbour_miss_m"] for x in v]
    return {"n": len(v), "shared_median": float(np.median(a)), "neighbour_median": float(np.median(b)),
            "neighbour_better": sum(q < p for p, q in zip(a, b))}
summary = {"all": stat(rows), "near_shared": stat([x for x in rows if not x["outlier"]]), "outliers": stat([x for x in rows if x["outlier"]])}
(W / "neighbour-test-561.json").write_text(json.dumps({"summary": summary, "rows": rows}, ensure_ascii=False, indent=1))
print(json.dumps(summary))
