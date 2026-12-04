"""Pick the flat sheets to measure by hand, 4 Dec 2026, before any of them is measured.
Population: placed sheets with NO accepted terrain fit, less the 3 catalogue faults and sheets that already have points.
Spread and random: k-means on sheet centres into 24 areas, then one sheet drawn at random from each (seed 20261210);
the rest of each area, in a random order, are the replacements if a sheet cannot be measured.
Run from the main checkout root. Writes <worktree>/work/indochine-100k/anchor-pick-561.json."""
import glob, json, math, datetime
from pathlib import Path
import numpy as np
W = Path(__file__).resolve().parents[2] / "work/indochine-100k"
K, SEED = 24, 20261210
FAULTS = ("Phu Diên Châu (W)", "Ban Khana (W)", "Kralanh (W)")
fit = {r["sheet"] for r in json.loads((W / "terrain-pool-read-561.json").read_text())["rows"] if r["accepted"]}
have = set(json.loads(Path("work/indochine-100k/approve-561-points.json").read_text()))
S = []
for f in sorted(glob.glob("work/indochine-100k/*-*-*-*-*.json")):
    d = json.load(open(f))
    if not (isinstance(d, dict) and "wgs84" in d and "corners" in d): continue
    if d["id"] in fit or d["id"] in have or d.get("name") in FAULTS: continue
    lon, lat = np.mean([d["wgs84"][c] for c in ("NW", "NE", "SE", "SW")], axis=0)
    S.append({"id": d["id"], "name": d["name"], "lat": round(float(lat), 4), "lon": round(float(lon), 4)})
X = np.array([[s["lon"] * math.cos(math.radians(s["lat"])), s["lat"]] for s in S])
rng = np.random.default_rng(SEED)
C = X[rng.choice(len(X), K, replace=False)]
for _ in range(100):
    lab = np.argmin(((X[:, None] - C[None]) ** 2).sum(2), 1)
    C = np.array([X[lab == j].mean(0) if (lab == j).any() else C[j] for j in range(K)])
areas = [[S[i] for i in rng.permutation(np.flatnonzero(lab == j))] for j in range(K) if (lab == j).any()]
areas.sort(key=lambda a: -a[0]["lat"])          # measure north to south
out = {"picked_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "seed": SEED,
       "population": len(S), "areas": areas}
(W / "anchor-pick-561.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
print(len(S), "sheets in the population;", len(areas), "areas, sizes", sorted(len(a) for a in areas))
for a in areas: print(f"  {a[0]['name']:22s} {a[0]['lat']:6.2f} N {a[0]['lon']:7.2f} E   (+{len(a)-1} replacements)")
