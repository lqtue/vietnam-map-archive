"""Kompong Som (W): fit candidates to the hand points and apply the rule in docs/research/terrain-coast-561.md.
Report only. Run from the main checkout root. Reads hand-points-561-2026-12-05-kso.json (new points); writes <worktree>/work/indochine-100k/kso-fit-561.json."""
import json, math, os, sys
from pathlib import Path
import numpy as np
from scipy.interpolate import RBFInterpolator
HERE = Path(__file__).resolve(); sys.path.insert(0, str(HERE.parent))
import grid_trial_561 as R
SID = "f00e68db-12b5-4005-85ab-055a8973e066"
SCALE = np.array([8.5, -8.46])                         # sheet metres per scan pixel, east and north
BAND = 3000                                            # scan x: west of this is the western band

def places(pairs):
    """Merge clicks within 60 px into one place; -> px (n,2), modern latlon (n,2), round of first click."""
    out = []
    for p in pairs:
        for o in out:
            if math.dist(p["pixel"], o[0][0]) < 60: o.append((p["pixel"], p["modern"], p.get("round"))); break
        else: out.append([(p["pixel"], p["modern"], p.get("round"))])
    return (np.array([np.mean([c[0] for c in o], axis=0) for o in out]), np.array([np.mean([c[1] for c in o], axis=0) for o in out]),
            [max(c[2] or 0 for c in o) for o in out])

def similarity(x, y):
    n = len(x); A = np.zeros((2 * n, 4)); A[0::2] = np.c_[np.ones(n), np.zeros(n), x[:, 0], -x[:, 1]]; A[1::2] = np.c_[np.zeros(n), np.ones(n), x[:, 1], x[:, 0]]
    t = np.linalg.lstsq(A, y.ravel(), rcond=None)[0]
    return lambda q: np.c_[t[0] + t[2] * q[:, 0] - t[3] * q[:, 1], t[1] + t[3] * q[:, 0] + t[2] * q[:, 1]]
def affine(x, y):
    T = np.linalg.lstsq(np.c_[x, np.ones(len(x))], y, rcond=None)[0]
    return lambda q: np.c_[q, np.ones(len(q))] @ T
def spline(x, y):
    f = RBFInterpolator(x, y, kernel="thin_plate_spline", degree=1)
    return f

if __name__ == "__main__":
    old = R.hand_points()[SID]
    state = os.environ.get("APPROVE_STATE")                      # smoke tests read a copy and write beside it
    src = Path(state, "approve-561-points.json") if state else R.W / "hand-points-561-2026-12-05-kso.json"
    now = json.loads(src.read_text())[SID]["pairs"]
    new = [p for p in now if p.get("round") == 3]
    if len(new) < 6: sys.exit(f"{len(new)} of 6 new points")
    px, mod, rnd = places(old + new)
    base = R.placement(SID, "Kompong Som (W)")[0](px)
    k = np.cos(np.radians(mod[:, 0]))
    miss = np.c_[(mod[:, 1] - base[:, 0]) * 111320 * k, (mod[:, 0] - base[:, 1]) * 110574]          # what the grid leaves
    local = px * SCALE / 1000
    west = px[:, 0] < BAND
    res = {}
    res["printed grid"] = np.linalg.norm(miss, axis=1)          # the trial placement, shared shift already in it
    for name, fit in (("one shift-turn-scale", similarity), ("one affine", affine), ("thin-plate spline", spline), ("each band its own", similarity)):
        e = np.full(len(px), np.nan)
        for i in range(len(px)):
            keep = np.arange(len(px)) != i
            if name == "each band its own": keep &= west == west[i]
            e[i] = np.linalg.norm(fit(local[keep], miss[keep])(local[i:i + 1])[0] - miss[i])
        res[name] = e
    table = {n: {"median_m": round(float(np.median(e))), "max_m": round(float(e.max()))} for n, e in res.items()}
    best = min(("one shift-turn-scale", "one affine", "thin-plate spline"), key=lambda n: table[n]["median_m"])   # publishable
    corners = np.array(list(R.G.sheet(SID)["corners"].values()), float)
    drift = {n: [round(float(v)) for v in np.linalg.norm(f(local, miss)(corners * SCALE / 1000), axis=1)]
             for n, f in (("one shift-turn-scale", similarity), ("one affine", affine), ("thin-plate spline", spline))}
    adopt = table[best]["median_m"] <= 500 and table[best]["max_m"] <= 1000
    new_place = np.array([r == 3 for r in rnd])
    fit = similarity(local[west & ~new_place], miss[west & ~new_place])
    clean = np.linalg.norm(fit(local[west & new_place]) - miss[west & new_place], axis=1)
    out = {"places": len(px), "west": int(west.sum()), "east": int((~west).sum()), "left_out": table, "best": best, "adopt": bool(adopt), "corner_drift_m_NW_NE_SE_SW": drift,
           "clean_west_check_m": [round(float(v)) for v in clean],
           "rows": [{"pixel": [round(float(v)) for v in p], "band": "west" if w else "east", "new": bool(n), "left_out_m": {m: round(float(res[m][i])) for m in res}}
                    for i, (p, w, n) in enumerate(zip(px, west, new_place))]}
    (Path(state or R.W) / "kso-fit-561.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=1))
