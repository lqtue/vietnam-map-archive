"""Apply the rule in docs/research/terrain-coast-561.md ('Spread-out hand set') to the hand points. Writes a report only:
<worktree>/work/indochine-100k/refit-561.json. Changes no sheet file.
Run from anywhere:  python3 scripts/indochine100k/refit_561.py work/indochine-100k/hand-points-561-2026-12-04-spread.json"""
import csv, hashlib, json, math, sys
from pathlib import Path
import numpy as np
W = Path(__file__).resolve().parents[2] / "work/indochine-100k"
src = Path(sys.argv[1] if len(sys.argv) > 1 else "work/indochine-100k/approve-561-points.json")
P = json.loads(src.read_text())
areas = json.loads((W / "anchor-pick-561.json").read_text())["areas"]
optc = {r["sheet"]: (float(r["east_m"]), float(r["north_m"])) for r in csv.DictReader((W / "correction-561-c-table.csv").open())}
rows = []
for i, area in enumerate(areas):
    for s in area:                                   # first sheet of the area (in drawn order) with 3+ live pairs
        q = [p for p in P.get(s["id"], {}).get("pairs", []) if p["view"] == "live"]
        if len(q) >= 3:
            m = np.median([[p["east_m"], p["north_m"]] for p in q], axis=0)
            rows.append({"area": i, "sheet": s["id"], "name": s["name"], "lat": s["lat"], "lon": s["lon"], "pairs": len(q),
                         "east_m": float(m[0]), "north_m": float(m[1]), "option_c": optc[s["id"]],
                         "farthest_m": round(max(math.dist((p["east_m"], p["north_m"]), m) for p in q))})
            break
out = {"points_file": src.name, "points_sha256": hashlib.sha256(src.read_bytes()).hexdigest(), "areas_measured": len(rows), "rows": rows}
if len(rows) < 18:
    out["verdict"] = f"no verdict: {len(rows)} of {len(areas)} areas measured, 18 needed"
else:
    Y = np.array([[r["east_m"], r["north_m"]] for r in rows]); C = np.array([r["option_c"] for r in rows])
    med, cmed = np.median(Y, axis=0), np.median(C, axis=0)
    within = lambda T: float((np.linalg.norm(Y - T, axis=1) <= 500).mean())
    rng = np.random.default_rng(20261211)
    boot = np.array([np.median(Y[rng.integers(len(Y), size=len(Y))], axis=0) for _ in range(5000)])
    X = np.c_[np.ones(len(rows)), [r["lat"] for r in rows], [r["lon"] for r in rows]]
    loo_one, loo_plane = [], []
    for i in range(len(rows)):
        k = np.arange(len(rows)) != i
        loo_one.append(np.linalg.norm(Y[i] - np.median(Y[k], axis=0)))
        loo_plane.append(np.linalg.norm(Y[i] - X[i] @ np.linalg.lstsq(X[k], Y[k], rcond=None)[0]))
    out.update(median_m=med.tolist(), median_95=np.percentile(boot, [2.5, 97.5], axis=0).tolist(), option_c_m=cmed.tolist(),
               share_within_500_of_c=within(C), share_within_500_of_median=within(med),
               loo_median_miss_one=float(np.median(loo_one)), loo_median_miss_plane=float(np.median(loo_plane)))
    if np.all(np.abs(med - cmed) <= 150) and within(C) >= 0.8: out["verdict"], T = "option C stands", C
    elif within(med) >= 0.8: out["verdict"], T = "refit: one shift = the median, these sheets only", med
    else: out["verdict"], T = "no single shift: apply nothing blanket", None
    out["use_plane"] = bool(np.median(loo_one) - np.median(loo_plane) >= 50)
    if T is not None:
        far = np.linalg.norm(Y - T, axis=1) > 500
        out["keep_own_hand_value"] = [r["name"] for r, f in zip(rows, far) if f]
(W / "refit-561.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
print(json.dumps({k: v for k, v in out.items() if k != "rows"}, ensure_ascii=False, indent=1))
