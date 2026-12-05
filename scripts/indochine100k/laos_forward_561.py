"""Forward test: own height shift against the shared shift on points clicked after the heights were on record.
Rule: docs/research/terrain-coast-561.md ('Forward test of the own height shift').
Run from the main checkout root with the system python3. Writes laos-forward-561.json."""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve(); sys.path.insert(0, str(HERE.parent))
import grid_trial_561 as R
W = R.W
IDS = ["02e923e5-efbb-4c55-bd67-962f7fae8e33", "543d4a4b-49f2-4648-80a8-1464284136cb", "827cfedf-312e-43de-9448-607462f4de31"]
t = json.loads((W / "grid-trial-561-hand.json").read_text())
R.ON_FRAME.update(t["on_frame"])
R.use_corners({s["sheet"]: s["corners"] for s in t["sheets"]}, *t["scale_median_px"][0], *t["scale_median_px"][1])
name = {s["sheet"]: s["name"] for s in t["sheets"]}
H = {r["sheet"]: r for p in (0, 1) for r in json.loads((W / f"terrain-grid-561.part{p}.json").read_text())}
P = json.loads(Path("work/indochine-100k/approve-561-points.json").read_text())
shared = tuple(R.SHIFT)
rows, a_all, b_all, kept = [], [], [], {}
for sid in IDS:
    pairs = [q for q in P.get(sid, {}).get("pairs", []) if q.get("round") == 4]
    kept[sid] = pairs
    if len(pairs) < 3: sys.exit(f"{name[sid]}: {len(pairs)} points, needs 3")
    px = np.array([q["pixel"] for q in pairs], float); m = np.array([q["modern"] for q in pairs])
    out = {}
    for k, shift in (("shared", shared), ("own", (H[sid]["east_m"], H[sid]["north_m"]))):
        R.SHIFT = shift
        p = R.placement(sid, name[sid])[0](px)
        de = (m[:, 1] - p[:, 0]) * 111320 * np.cos(np.radians(m[:, 0])); dn = (m[:, 0] - p[:, 1]) * 110574
        out[k] = (np.hypot(de, dn), round(float(np.median(de))), round(float(np.median(dn))))
    a, b = out["shared"][0], out["own"][0]; a_all += list(a); b_all += list(b)
    rows.append({"name": name[sid], "points": len(pairs), "miss_shared_m": round(float(np.median(a))), "miss_own_m": round(float(np.median(b))),
                 "left_over_after_own_east_north_m": list(out["own"][1:]), "each_point_own_m": [round(float(v)) for v in b]})
closer = sum(r["miss_own_m"] < r["miss_shared_m"] for r in rows)
pooled = [round(float(np.median(a_all))), round(float(np.median(b_all)))]
res = {"sheets": rows, "closer_on": closer, "pooled_median_m_shared_own": pooled, "passes": bool(closer == 3 and pooled[1] < 500)}
(W / "laos-forward-561.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
(W / "laos-forward-561-points.json").write_text(json.dumps(kept, indent=1))      # a copy: the working file is outside git
for r in rows: print(r)
print({k: v for k, v in res.items() if k != "sheets"})
