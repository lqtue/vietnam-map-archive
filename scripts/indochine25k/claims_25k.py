#!/usr/bin/env python3
"""Numbers the placement preprint quotes beyond the two scorers' own output (exploratory rows marked so).
Writes work/indochine-25k/claims.json. Deterministic (seeded bootstrap)."""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve(); ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(ROOT / "scripts/indochine100k"))
import blind_25k as T

B, _ = T.adapt(); P = B.load_points(); S = json.loads((ROOT / "work/indochine-25k/score.json").read_text())
b = np.array([s["B_m"] for s in S["sheets"]]); rng = np.random.default_rng(20261208)
boot = [np.median(rng.choice(b, len(b))) for _ in range(10000)]
E, N = [], []
for sid, v in P["sheets"].items():
    if len(v["pairs"]) < 2:
        continue
    lat, lon = np.array([p["modern"] for p in v["pairs"]]).T
    at = B.warp(B.published(sid))([p["pixel"] for p in v["pairs"]])
    E += list((lon - at[:, 0]) * 111320 * np.cos(np.radians(lat))); N += list((lat - at[:, 1]) * 110574)
E, N = np.array(E), np.array(N); pb = np.hypot(E - 480, N + 26)
m = lambda a, c: float(np.hypot((a[1] - c[1]) * 111320 * np.cos(np.radians(a[0])), (a[0] - c[0]) * 110574))
rep = [m(P["sheets"][s]["pairs"][i]["modern"], r["modern"]) for r in P["repeat_done"] for s, i in [r["of"]]]
L = json.loads((ROOT / "work/lineage-100k/score.json").read_text())["sheets"]
tail = {k: [sum(d["r"] > 300 for d in L if d["class"] == k), sum(d["class"] == k for d in L)] for k in ("S", "SU", "A", "M")}
A = [d for d in L if d["class"] == "A"]
src = {n: [d["r"] for d in A if ("IGN" in d["years"]) == ign] for n, ign in (("RAF", False), ("IGN", True))}
out = {
    "25k_B_median_interval95": [round(float(x)) for x in np.percentile(boot, [2.5, 97.5])],
    "25k_far_sheets_B_m": sorted(round(x) for x in b if x > 500),
    "25k_points": {"n": len(pb), "median_B": round(float(np.median(pb))), "within_200": int((pb <= 200).sum()), "over_500": int((pb > 500).sum())},
    "25k_reader_repeat_m": {"median": round(float(np.median(rep))), "far": sorted(round(x) for x in rep if x > 1000)},
    "lineage_over_300m_exploratory": tail,
    "lineage_A_by_source_exploratory": {k: {"n": len(v), "median": round(float(np.median(v))), "over_300": sum(x > 300 for x in v)} for k, v in src.items()},
}
(ROOT / "work/indochine-25k/claims.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out))
