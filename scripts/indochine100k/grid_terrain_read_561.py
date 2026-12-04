"""Apply the step-3 rule in docs/research/terrain-coast-561.md to terrain-grid-561.part*.json. Report only.
Run from the main checkout root:  python3 <worktree>/scripts/indochine100k/grid_terrain_read_561.py
Writes <worktree>/work/indochine-100k/terrain-grid-read-561.json."""
import csv, glob, json, math, sys
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from scipy.stats import theilslopes
from pyproj import Transformer
HERE = Path(__file__).resolve(); sys.path.insert(0, str(HERE.parent))
import grid_place_561 as G
import grid_turn_561 as T
W = G.W

def predicted_turn(r):
    return T.predicted(r["centre_lat"], r["centre_lon"])

def frame_fits(sid):
    d = G.sheet(sid)
    return abs(d["quad"]["w"] * G.SX / 1000 / 37.5 - 1) <= 0.025 and abs(d["quad"]["h"] * G.SY / 1000 / 50 - 1) <= 0.025

def pooled(rows):
    v = np.array([[r["east_m"], r["north_m"]] for r in rows]); med = np.median(v, axis=0)
    return med, float(np.median(np.linalg.norm(v - med, axis=1))), int((np.abs(v - med) > 250).any(axis=1).sum())

# 3-parameter datum: Clarke local position read on WGS 84, plus a geocentric translation
_to_xyz = Transformer.from_crs("+proj=longlat +ellps=clrk80ign +no_defs", "+proj=geocent +ellps=clrk80ign +no_defs", always_xy=True)
_xyz_wgs = Transformer.from_crs("+proj=geocent +ellps=WGS84 +no_defs", "+proj=longlat +ellps=WGS84 +no_defs", always_xy=True)

def datum_parts(lat, lon):
    """lat/lon of the sheet centre on the local (Clarke) datum -> (ellipsoid-change east/north metres, 2x3 matrix of the translation)."""
    X, Y, Z = _to_xyz.transform(lon, lat, 0.0)
    lo, la, _ = _xyz_wgs.transform(X, Y, Z)
    base = np.array([(lo - lon) * 111320 * math.cos(math.radians(lat)), (la - lat) * 110574])
    f, l = math.radians(lat), math.radians(lon)
    M = np.array([[-math.sin(l), math.cos(l), 0], [-math.sin(f) * math.cos(l), -math.sin(f) * math.sin(l), math.cos(f)]])
    return base, M

def datum_fit(parts, obs):
    A = np.array([p[1] for p in parts]).reshape(-1, 3); y = (obs - np.array([p[0] for p in parts])).ravel()
    return least_squares(lambda t: A @ t - y, np.zeros(3), loss="soft_l1", f_scale=150).x

if __name__ == "__main__":
    old = {r["sheet"]: r for r in json.load(open(W / "terrain-pool-read-561.json"))["rows"]}
    new = {}
    for f in sorted(glob.glob(str(W / "terrain-grid-561.part*.json"))):
        for r in json.load(open(f)):
            new[r["sheet"]] = r
    errors = [old[i]["name"] for i, r in new.items() if "error" in r]
    done = [i for i, r in new.items() if "error" not in r]
    both = [i for i in done if old[i]["accepted"] and new[i]["accepted"]]
    S = [i for i in both if frame_fits(i)]
    lm, ls, lo_ = pooled([old[i] for i in S]); gm, gs, go_ = pooled([new[i] for i in S])
    verdict = "kill" if gs >= ls else "pass" if go_ < lo_ else "no verdict"
    out = {"fitted": len(done), "errors": errors, "set": len(S),
           "live": {"pooled_m": [round(float(v)) for v in lm], "spread_m": round(ls), "over_250": lo_},
           "grid": {"pooled_m": [round(float(v)) for v in gm], "spread_m": round(gs), "over_250": go_}, "verdict": verdict,
           "ncc_median_change": round(float(np.median([new[i]["ncc"] - old[i]["ncc"] for i in S])), 4),
           "ncc_higher_on": int(sum(new[i]["ncc"] > old[i]["ncc"] for i in S)),
           "accepted_all": {"live": sum(old[i]["accepted"] for i in done), "grid": sum(new[i]["accepted"] for i in done)},
           "vang_vieng_w": [new[i]["accepted"] for i in done if old[i]["name"] == "Vang Vieng (W)"]}
    # the old outliers
    outliers = [r["sheet"] for r in csv.DictReader((W / "correction-561-d-table.csv").open()) if r["kind"] == "terrain outlier"]
    ol = []
    for i in outliers:
        if i not in new or "error" in new[i]: ol.append({"name": i, "missing": True}); continue
        r = new[i]
        ol.append({"name": r["name"], "turn_deg": round(predicted_turn(r), 2), "odd_frame": not frame_fits(i), "accepted": r["accepted"],
                   "still_out": bool((np.abs(np.array([r["east_m"], r["north_m"]]) - gm) > 250).any()), "grid_m": [r["east_m"], r["north_m"]],
                   "live_m": [old[i]["east_m"], old[i]["north_m"]]})
    out["old_outliers"] = {"n": len(ol), "turned_or_odd": sum(x.get("odd_frame", False) or abs(x.get("turn_deg", 0)) >= 0.4 for x in ol),
                           "still_out": sum(x.get("still_out", True) for x in ol), "rows": ol}
    # turn test on half differences
    pred = np.array([predicted_turn(new[i]) for i in S])
    for key, rows in (("live", old), ("grid", new)):
        d = np.array([rows[i]["top_half"][0] - rows[i]["bottom_half"][0] for i in S])
        s, c, a, b = theilslopes(d, pred, 0.95)
        out["turn_slope_" + key] = [round(float(s)), round(float(a)), round(float(b))]
        out["half_diff_sd_m_" + key] = round(float(1.4826 * np.median(np.abs(d - np.median(d)))))
    lat = np.array([new[i]["centre_lat"] for i in S]); nn = np.array([new[i]["north_m"] for i in S])
    s, c, a, b = theilslopes(nn, lat, 0.95)
    out["north_slope_m_per_deg"] = [round(float(s), 1), round(float(a), 1), round(float(b), 1)]
    if a > 0 or b < 0:
        parts = [datum_parts(new[i]["centre_lat"], new[i]["centre_lon"]) for i in S]
        obs = np.array([[new[i]["east_m"], new[i]["north_m"]] for i in S])
        flat, dat = [], []
        for k in range(len(S)):
            keep = np.arange(len(S)) != k
            flat.append(np.linalg.norm(obs[k] - np.median(obs[keep], axis=0)))
            t = datum_fit([p for j, p in enumerate(parts) if j != k], obs[keep])
            dat.append(np.linalg.norm(obs[k] - (parts[k][0] + parts[k][1] @ t)))
        t = datum_fit(parts, obs)
        out["datum"] = {"loo_median_flat_m": round(float(np.median(flat))), "loo_median_datum_m": round(float(np.median(dat))),
                        "keep": bool(np.median(dat) <= 0.9 * np.median(flat)), "translation_m": [round(float(v), 1) for v in t]}
    (W / "terrain-grid-read-561.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k != "old_outliers"}, ensure_ascii=False))
    print("old outliers:", {k: v for k, v in out["old_outliers"].items() if k != "rows"})
    for x in ol: print("  ", x)
