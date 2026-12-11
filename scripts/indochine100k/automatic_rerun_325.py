#!/usr/bin/env python3
"""What the human steps bought on the 1st edition. Rule: docs/research/automatic-rerun-325.md.
Run from the main checkout:  python3 <worktree>/scripts/indochine100k/automatic_rerun_325.py"""
import copy, json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve(); sys.path.insert(0, str(HERE.parent))
import blind_561 as B
import grid_test_325 as G
W = HERE.parents[2] / "work/indochine-100k"
G.B = B; G.adapt()
ROWS = {r["id"]: r for r in G.grid()["rows"]}
AUDIT = json.loads((W / "corner-audit-325/audit.json").read_text())
SA, SB = G.SHIFT, (514.0, -27.0)

def auto_row(r):
    mine = [a for a in AUDIT if a["sid"] == r["id"]]
    out, kept = copy.deepcopy(r), []
    for g in out["gcps"]:
        near = min(mine, key=lambda a: np.hypot(*(np.array(a["live"]) - g["px"])), default=None)
        if near is None or np.hypot(*(np.array(near["live"]) - g["px"])) > 60 or not near.get("ok"):
            continue
        g["px"] = list(near["new"]); kept.append(g)
    out["gcps"] = kept
    return out if len(kept) >= 3 else None

def err(row, pairs, shift):
    lat, lon = np.array([p["modern"] for p in pairs], float).T
    at = B.warp(G.annotation(row))([p["pixel"] for p in pairs])
    e = (lon - at[:, 0]) * 111320 * np.cos(np.radians(lat)) - shift[0]; n = (lat - at[:, 1]) * 110574 - shift[1]
    return float(np.median(np.hypot(e, n)))

def boot(x, seed=1210):
    x = np.array(x, float); b = np.median(np.random.default_rng(seed).choice(x, (10000, len(x))), axis=1)
    return [round(float(v)) if np.isfinite(v) else "inf" for v in np.percentile(b, [2.5, 97.5])]

P = B.load_points(); rows = []
for sid in B.queue(P):
    v = P["sheets"].get(sid)
    if not v or len(v["pairs"]) < 2: continue
    r = ROWS[sid]; ar = auto_row(r)
    rows.append({"name": v["name"], "A": round(err(r, v["pairs"], SA)), "Bshift": round(err(r, v["pairs"], SB)),
                 "B": round(err(ar, v["pairs"], SB)) if ar else None, "B_points": len(ar["gcps"]) if ar else 0, "points": len(r["gcps"])})
def summ(key, only_placed=True):
    x = [r[key] for r in rows if r["B"] is not None] if only_placed else [r[key] if r[key] is not None else np.inf for r in rows]
    return {"sheets": len(x), "median": round(float(np.median(x))) if np.isfinite(np.median(x)) else "inf", "interval": boot(x), "over_600": int(sum(np.array(x) > 600))}
out = {"scored": len(rows), "B_unplaced": [r["name"] for r in rows if r["B"] is None],
       "A_all": summ("A", False), "Bshift_all": summ("Bshift", False),
       "on_B_placed": {"A": summ("A"), "Bshift": summ("Bshift"), "B": summ("B")},
       "B_unplaced_as_failures": summ("B", False), "rows": rows}
(W / "automatic-rerun-325.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=1, ensure_ascii=False))
for r in rows: print(r)
