"""Can a few spread-out sheets stand in for all? Simulation on the 127 accepted terrain fits (upland only), 4 Dec 2026.
Pick k sheets spread out (farthest point, random start, seed 20261209, 100 repeats), predict every other sheet from them,
and compare with one shift from all 127. Same witness on both sides. Writes work/indochine-100k/anchor-sim-561.json."""
import json, math
from pathlib import Path
import numpy as np
W = Path(__file__).resolve().parents[2] / "work/indochine-100k"
rows = [r for r in json.loads((W / "terrain-pool-read-561.json").read_text())["rows"] if r["accepted"]]
X = np.array([[r["centre_lon"] * math.cos(math.radians(r["centre_lat"])) * 111.32, r["centre_lat"] * 110.574] for r in rows])
Y = np.array([[r["east_m"], r["north_m"]] for r in rows]); N = len(rows)
D = np.linalg.norm(X[:, None] - X[None], axis=2)
def spread(k, start):
    s = [start]
    while len(s) < k: s.append(int(np.argmax(D[:, s].min(1))))
    return s
rng = np.random.default_rng(20261209); out = {}
for k in (10, 20, 30, 50):
    acc = {}
    for _ in range(100):
        a = spread(k, int(rng.integers(N))); rest = [i for i in range(N) if i not in a]; A = Y[a]
        d = D[np.ix_(rest, a)]; w = 1 / np.maximum(d, 1) ** 2
        G = np.c_[np.ones(k), X[a] - X.mean(0)]; H = np.c_[np.ones(len(rest)), X[rest] - X.mean(0)]
        for name, P in (("median of the picks", np.median(A, 0)), ("nearest pick", A[d.argmin(1)]),
                        ("distance-weighted", (w @ A) / w.sum(1)[:, None]), ("plane", H @ np.linalg.lstsq(G, A, rcond=None)[0]),
                        ("one shift from all 127", np.array([471.4, -56.0]))):
            e = np.linalg.norm(Y[rest] - P, axis=1)
            acc.setdefault(name, []).append((np.median(e), (e > 250).mean(), (e > 500).mean()))
    out[k] = {n: dict(zip(("median_miss_m", "share_over_250", "share_over_500"), np.mean(v, 0).round(3).tolist())) for n, v in acc.items()}
(W / "anchor-sim-561.json").write_text(json.dumps(out, indent=1))
for k, v in out.items():
    print(k, {n: (round(x["median_miss_m"]), round(100 * x["share_over_250"]), round(100 * x["share_over_500"])) for n, x in v.items()})
