"""South Laos: shared shift against each sheet's own height shift, on Tue's hand points.
Rule: docs/research/terrain-coast-561.md ('South Laos with each sheet's own height shift').
Run from the main checkout root with the system python3. Writes laos-height-561.json."""
import json, math, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve(); sys.path.insert(0, str(HERE.parent))
import grid_trial_561 as R
W = R.W
NAMES = ["Attopeu (W)", "Attopeu (E)", "Haute-Sé Kong (W)", "Haute Sé Kong (E)", "Ban Phone (E)"]
stored = {}
t = json.loads((W / "grid-trial-561-hand.json").read_text())
T = {s["name"]: s for s in t["sheets"]}
for n in NAMES: stored[n] = R.G.sheet(T[n]["sheet"])["corners"]
R.ON_FRAME.update(t["on_frame"])
R.use_corners({s["sheet"]: s["corners"] for s in t["sheets"]}, *t["scale_median_px"][0], *t["scale_median_px"][1])
H = {r["sheet"]: r for p in (0, 1) for r in json.loads((W / f"terrain-grid-561.part{p}.json").read_text())}
points = R.hand_points(); shared = tuple(R.SHIFT)

def miss(sid, name, shift):
    R.SHIFT = shift
    pairs = points[sid]
    p = R.placement(sid, name)[0](np.array([q["pixel"] for q in pairs], float)); m = np.array([q["modern"] for q in pairs])
    return np.hypot((m[:, 1] - p[:, 0]) * 111320 * np.cos(np.radians(m[:, 0])), (m[:, 0] - p[:, 1]) * 110574)

rows, a_all, b_all = [], [], []
for n in NAMES:
    sid = T[n]["sheet"]; h = H.get(sid)
    own = (h["east_m"], h["north_m"]) if h and h["accepted"] else shared
    a, b = miss(sid, n, shared), miss(sid, n, own); a_all += list(a); b_all += list(b)
    rows.append({"name": n, "points": len(a), "own_shift_m": list(own), "passes_null": bool(h and h["accepted"]),
                 "miss_shared_m": round(float(np.median(a))), "miss_own_m": round(float(np.median(b))),
                 "top_half_m": h and h["top_half"][:2], "bottom_half_m": h and h["bottom_half"][:2],
                 "corner_step_px": round(max(math.dist(T[n]["corners"][c], stored[n][c]) for c in stored[n]), 1)})
closer = sum(r["miss_own_m"] < r["miss_shared_m"] for r in rows)
pooled = [round(float(np.median(a_all))), round(float(np.median(b_all)))]
out = {"sheets": rows, "closer_on": closer, "points": len(a_all), "pooled_median_m_shared_own": pooled,
       "passes": bool(closer >= 4 and pooled[1] < 500)}
(W / "laos-height-561.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
for r in rows: print(r)
print({k: v for k, v in out.items() if k != "sheets"})
