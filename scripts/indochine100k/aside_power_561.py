"""Which set-aside sheets can 4 clicks resolve? Rule in docs/research/terrain-coast-561.md ('Amendment').
Run from the main checkout root:  python3 <worktree>/scripts/indochine100k/aside_power_561.py
Writes <worktree>/work/indochine-100k/aside-power-561.json."""
import importlib.util, json, math, re
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent
W = H.parents[1] / "work/indochine-100k"
spec = importlib.util.spec_from_file_location("a", H / "aside_fit_561.py"); A = importlib.util.module_from_spec(spec); spec.loader.exec_module(A)
L = A.L; SX, SY = A.SX, A.SY
P = json.loads((W / "hand-points-561-2026-12-04-spread.json").read_text())
R = json.loads((W / "refit-561.json").read_text())
res = []
for r in R["rows"]:
    if math.dist((r["east_m"], r["north_m"]), r["option_c"]) > 500: continue
    q = np.array([[p["east_m"], p["north_m"]] for p in P[r["sheet"]]["pairs"] if p["view"] == "live"], float)
    res += list((q - q.mean(0)) * math.sqrt(len(q) / (len(q) - 1)))
res = np.array(res)
reviewed = set(re.findall(r'"([0-9a-f-]{36})"', (H / "indochine100k_georef.py").read_text().split("SOURCE_REVIEWED_AXES_DISAGREE = {")[1].split("\n}")[0]))
rng = np.random.default_rng(20261211); rows = []; N = 20000
for s in L.get("listed", L["click"]):        # the 22 as first listed
    d = json.loads(Path(f"work/indochine-100k/{s['sheet']}.json").read_text())
    c = np.array(list(d["corners"].values()), float); lo, hi = c.min(0), c.max(0)
    sx, sy = d["m_per_px"]
    rej1 = fail = 0
    for _ in range(N):
        q = np.array([[0.25, 0.25], [0.75, 0.25], [0.75, 0.75], [0.25, 0.75]]) + rng.uniform(-0.12, 0.12, (4, 2))
        px = lo + q * (hi - lo)
        e = res[rng.integers(len(res), size=4)]
        X, Y = sx * px[:, 0] + e[:, 0], -sy * px[:, 1] + e[:, 1]
        b = np.polyfit(px[:, 0], X, 1)[0]; dd = -np.polyfit(px[:, 1], Y, 1)[0]
        rej1 += abs(b / SX - 1) > 0.03 or abs(dd / SY - 1) > 0.03
        o = np.c_[X - SX * px[:, 0], Y + SY * px[:, 1]]                       # check 2 if the truth were the clean scale
        o0 = e
        miss = [np.linalg.norm(o0[i] - np.median(np.delete(o0, i, 0), axis=0)) for i in range(4)]
        fail += np.median(miss) > 500 or max(miss) > 1000
    gap = max(abs(sx / SX - 1), abs(sy / SY - 1))
    rows.append({"sheet": s["sheet"], "name": s["name"], "stored_scale_off": round(float(gap), 4), "check1_rejects_stored": round(rej1 / N, 3),
                 "check2_fails_by_noise": round(fail / N, 3), "reviewed_real_distortion": s["sheet"] in reviewed,
                 "click": bool(rej1 / N >= 0.8 or s["name"] in ("Phong-Saly (W)", "Tri Binh (W)", "Russey Chrum (W)"))})
json.dump({"residuals": len(res), "residual_sd_m": [round(float(v)) for v in res.std(0)], "rows": rows},
          (W / "aside-power-561.json").open("w"), ensure_ascii=False, indent=1)
print("residuals", len(res), "sd", res.std(0).round(), "median |r|", np.median(np.linalg.norm(res, axis=1)).round(), "share >1 km", (np.linalg.norm(res, axis=1) > 1000).mean().round(3))
for r in sorted(rows, key=lambda r: -r["check1_rejects_stored"]):
    print(f"{r['name']:24s} off {100*r['stored_scale_off']:5.1f}%  c1 rejects stored {r['check1_rejects_stored']:.2f}  c2 noise-fail {r['check2_fails_by_noise']:.2f}  reviewed {r['reviewed_real_distortion']}  click {r['click']}")
