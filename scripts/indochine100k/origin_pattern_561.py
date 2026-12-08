"""Origin pattern on the 2nd edition (docs/research/origin-pattern-561.md, rule committed f4a19440).
Run from the worktree root: python3 scripts/indochine100k/origin_pattern_561.py
Writes work/indochine-100k/origin-pattern-561.json and docs/research/origin-pattern-561.png."""
import glob, json, math
from pathlib import Path
import numpy as np
from pyproj import Geod
from scipy.stats import theilslopes

ROOT = Path(__file__).resolve().parents[2]
W = ROOT / "work/indochine-100k"
ORIG_LAT = 21 + 1 / 60 + 58.414 / 3600
ORIG_LON = 105.8372291667
A, F = 6378137.0, 1 / 298.257223563
E2 = F * (2 - F)
ASEC = math.pi / 648000
GEOD = Geod(ellps="WGS84")
NB, SEED, PASS_ARCSEC, PASS_M = 5000, 20261208, 2.0, 60.0


def prep(rows):
    out = []
    for r in rows:
        la = math.radians(r["centre_lat"]); s = math.sin(la)
        N = A / math.sqrt(1 - E2 * s * s); M = A * (1 - E2) / (1 - E2 * s * s) ** 1.5
        az, _, dist = GEOD.inv(ORIG_LON, ORIG_LAT, r["centre_lon"], r["centre_lat"])
        az = math.radians(az)
        out.append({"name": r["name"], "lat": r["centre_lat"], "lon": r["centre_lon"], "east_m": r["east_m"], "north_m": r["north_m"],
                    "east_as": r["east_m"] / (N * math.cos(la) * ASEC), "north_as": r["north_m"] / (M * ASEC),
                    "dist_km": dist / 1000, "rx": dist * math.sin(az), "ry": dist * math.cos(az)})
    return out


def pct(b):
    return [float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))]


def ols(x, y):
    X = np.c_[np.ones(len(x)), x]
    return np.linalg.lstsq(X, y, rcond=None)[0]


def slope_model(rows, xk, yk, rng, rscale):
    x = np.array([r[xk] for r in rows]); y = np.array([r[yk] for r in rows])
    b = ols(x, y)[1]
    boots = np.empty(NB)
    for k in range(NB):
        i = rng.integers(0, len(x), len(x)); boots[k] = ols(x[i], y[i])[1]
    lo, hi = pct(boots)
    R = float(np.percentile(x, 95) - np.percentile(x, 5))
    ts = theilslopes(y, x, 0.95)
    inc0 = lo <= 0 <= hi
    pas = inc0 and max(abs(lo), abs(hi)) * R < PASS_ARCSEC
    kill = (not inc0) and abs(b) * R >= PASS_ARCSEC
    return {"n": len(x), "slope": b, "ci": [lo, hi], "R": R, "implied_change": b * R, "implied_ci": [lo * R, hi * R],
            "theil_sen": [float(ts[0]), float(ts[2]), float(ts[3])], "pass": bool(pas), "kill": bool(kill),
            "status": "pass" if pas else "kill" if kill else "unclear"}


def two_var(rows, yk, rng):
    X = np.c_[np.ones(len(rows)), [r["dist_km"] / 100 for r in rows], [r["lat"] for r in rows]]
    y = np.array([r[yk] for r in rows]); b = np.linalg.lstsq(X, y, rcond=None)[0]
    bs = []
    for _ in range(NB):
        i = rng.integers(0, len(y), len(y)); bs.append(np.linalg.lstsq(X[i], y[i], rcond=None)[0])
    bs = np.array(bs)
    return {n: [float(b[k])] + pct(bs[:, k]) for k, n in enumerate(("intercept", "per_100km", "per_deg_lat"))}


def rot_scale(rows, rng):
    rx = np.array([r["rx"] for r in rows]); ry = np.array([r["ry"] for r in rows])
    ye = np.array([r["east_m"] for r in rows]); yn = np.array([r["north_m"] for r in rows])
    def fit(i):
        n = len(i); Z = np.zeros(n); O = np.ones(n)
        Xe = np.c_[O, Z, -ry[i], rx[i]]; Xn = np.c_[Z, O, rx[i], ry[i]]
        return np.linalg.lstsq(np.r_[Xe, Xn], np.r_[ye[i], yn[i]], rcond=None)[0]
    b = fit(np.arange(len(rows))); bs = np.array([fit(rng.integers(0, len(rows), len(rows))) for _ in range(NB)])
    r95 = float(np.percentile([r["dist_km"] for r in rows], 95) * 1000)
    out = {"e0_m": [float(b[0])] + pct(bs[:, 0]), "n0_m": [float(b[1])] + pct(bs[:, 1]), "r95_km": r95 / 1000}
    for k, n in ((2, "theta_rad"), (3, "scale")):
        lo, hi = pct(bs[:, k]); inc0 = lo <= 0 <= hi
        pas = inc0 and max(abs(lo), abs(hi)) * r95 < PASS_M
        kill = (not inc0) and abs(b[k]) * r95 >= PASS_M
        out[n] = {"est": float(b[k]), "ci": [lo, hi], "implied_m_at_p95": float(b[k] * r95), "implied_ci_m": [lo * r95, hi * r95],
                  "status": "pass" if pas else "kill" if kill else "unclear"}
    out["theta_arcsec"] = [out["theta_rad"]["est"] / ASEC] + [v / ASEC for v in out["theta_rad"]["ci"]]
    return out


def run(rows, tag):
    rng = np.random.default_rng(SEED)
    res = {"tag": tag, "n": len(rows), "dist_km_p5_p50_p95": [float(np.percentile([r["dist_km"] for r in rows], q)) for q in (5, 50, 95)],
           "lat_p5_p95": [float(np.percentile([r["lat"] for r in rows], q)) for q in (5, 95)],
           "east_as_median": float(np.median([r["east_as"] for r in rows])), "north_as_median": float(np.median([r["north_as"] for r in rows])),
           "east_as_sd": float(np.std([r["east_as"] for r in rows], ddof=1)), "north_as_sd": float(np.std([r["north_as"] for r in rows], ddof=1))}
    res["M1_east_on_dist100"] = slope_model([dict(r, d=r["dist_km"] / 100) for r in rows], "d", "east_as", rng, 1)
    res["M2_east_on_lat"] = slope_model(rows, "lat", "east_as", rng, 1)
    res["M3_north_on_dist100"] = slope_model([dict(r, d=r["dist_km"] / 100) for r in rows], "d", "north_as", rng, 1)
    res["M4_east"] = two_var(rows, "east_as", rng); res["M4_north"] = two_var(rows, "north_as", rng)
    res["M5_rot_scale"] = rot_scale(rows, rng)
    st = [res[k]["status"] for k in ("M1_east_on_dist100", "M2_east_on_lat", "M3_north_on_dist100")] + [res["M5_rot_scale"][k]["status"] for k in ("theta_rad", "scale")]
    killed = res["M1_east_on_dist100"]["status"] == "kill" or res["M5_rot_scale"]["theta_rad"]["status"] == "kill" or res["M5_rot_scale"]["scale"]["status"] == "kill"
    res["verdict"] = "pass" if all(s == "pass" for s in st) else "kill" if killed else "unclear"
    res["statuses"] = st
    return res


def main():
    grid = []
    for f in sorted(glob.glob(str(W / "terrain-grid-561.part*.json"))):
        grid += json.load(open(f))
    g_all = [r for r in grid if r.get("accepted") and "error" not in r]
    old = [r for r in json.load(open(W / "terrain-pool-read-561.json"))["rows"] if r["accepted"]]
    prim = prep(g_all); secondary = prep(old)
    med = np.median([[r["east_m"], r["north_m"]] for r in prim], axis=0)
    keep = [r for r in prim if abs(r["east_m"] - med[0]) <= 250 and abs(r["north_m"] - med[1]) <= 250]
    far = [r for r in prim if r not in keep]
    out = {"primary_grid": run(prim, "primary: grid placement, accepted"),
           "no_far": run(keep, "sensitivity 1: without sheets >250 m from the pooled median"),
           "old_placement": run(secondary, "sensitivity 2: old stored placement, accepted"),
           "far_sheets": [{k: r[k] for k in ("name", "lat", "lon", "east_m", "north_m", "east_as", "dist_km")} for r in far],
           "pooled_median_m": [float(v) for v in med]}
    (W / "origin-pattern-561.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.4))
    farn = {r["name"] for r in far}
    for a, yk, lab, key in ((ax[0], "east_as", "East offset (arc-seconds of longitude)", "M1_east_on_dist100"),
                            (ax[1], "north_as", "North offset (arc-seconds of latitude)", "M3_north_on_dist100")):
        for grp, col, nm in ((keep, "#1f77b4", "within 250 m of the pooled median"), (far, "#d62728", "over 250 m out (south Laos, highlands)")):
            a.scatter([r["dist_km"] for r in grp], [r[yk] for r in grp], s=16, c=col, label=nm, alpha=0.8)
        m = out["primary_grid"][key]
        xs = np.array([r["dist_km"] for r in prim]); ys = np.array([r[yk] for r in prim]); b = ols(xs / 100, ys)
        x0 = np.linspace(xs.min(), xs.max(), 50); a.plot(x0, b[0] + b[1] * x0 / 100, "k-", lw=1.2, label=f"OLS slope {m['slope']:+.2f}\" per 100 km ({m['ci'][0]:+.2f} to {m['ci'][1]:+.2f})")
        a.axhline(np.median(ys), color="grey", lw=0.8, ls=":")
        a.set_xlabel("distance from the Hanoi origin (km)"); a.set_ylabel(lab); a.legend(fontsize=7, loc="best")
    ax[0].set_title("East"); ax[1].set_title("North")
    fig.suptitle(f"2nd edition, height-fit offset of each accepted sheet on the grid placement (n = {len(prim)})", fontsize=10)
    fig.tight_layout(); fig.savefig(ROOT / "docs/research/origin-pattern-561.png", dpi=150)


main()
