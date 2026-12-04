"""Test in docs/research/terrain-coast-561.md ('Does the printed grid turn the sheets?'). Report only.
Run from the main checkout root:  python3 <worktree>/scripts/indochine100k/grid_turn_561.py
Writes <worktree>/work/indochine-100k/grid-turn-561.json."""
import json, math
from pathlib import Path
import numpy as np
W = Path(__file__).resolve().parents[2] / "work/indochine-100k"
SX, SY = json.loads((W / "aside-561.json").read_text())["scan_m_per_px"]
LON0, PHI1 = 115 * 0.9 + 2.33722917, math.radians(19 * 0.9)          # Mo 115 G from Paris, Lo 19 G

def bonne(lat, lon):
    """Spherical Bonne, unit radius: grid (x east, y north)."""
    f = math.radians(lat); rho = 1 / math.tan(PHI1) + PHI1 - f
    t = math.radians(lon - LON0) * math.cos(f) / rho
    return rho * math.sin(t), 1 / math.tan(PHI1) - rho * math.cos(t)

def predicted(lat, lon):
    """Bearing of grid north, degrees clockwise from true north."""
    h = 1e-4
    (x0, y0), (x1, y1) = bonne(lat - h, lon), bonne(lat + h, lon)
    return -math.degrees(math.atan2(x1 - x0, y1 - y0))               # minus the bearing of true north in the grid

def fitted(pairs):
    """Rigid fit from scan pixels (grid axes, metres) to modern positions: grid-north bearing in degrees, and spread."""
    a = np.array([[SX * p["pixel"][0], -SY * p["pixel"][1]] for p in pairs])
    ll = np.array([p["modern"] for p in pairs]); mx = 111320 * math.cos(math.radians(ll[:, 0].mean()))
    b = np.c_[ll[:, 1] * mx, ll[:, 0] * 110574]
    a, b = a - a.mean(0), b - b.mean(0)
    ccw = math.atan2((a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]).sum(), (a * b).sum())
    return -math.degrees(ccw), math.sqrt((a ** 2).sum()), ll[:, 0].mean(), ll[:, 1].mean()

def rows_for(points, ids, keep):
    out = []
    for sid, name in ids:
        q = [p for p in points[sid]["pairs"] if keep(p)]
        g, spread, la, lo = fitted(q)
        out.append({"sheet": sid, "name": name, "predicted_deg": round(predicted(la, lo), 3), "fitted_deg": round(g, 3), "spread_m": round(spread)})
    return out

def slope(rows):
    r = np.array([x["fitted_deg"] / x["predicted_deg"] for x in rows])
    w = np.array([abs(x["predicted_deg"]) * x["spread_m"] for x in rows])
    def wmed(r, w):
        i = np.argsort(r); c = np.cumsum(w[i]); return r[i][np.searchsorted(c, c[-1] / 2)]
    rng = np.random.default_rng(20261212)
    boot = [wmed(r[k], w[k]) for k in (rng.integers(len(r), size=len(r)) for _ in range(5000))]
    return float(wmed(r, w)), [float(v) for v in np.percentile(boot, [2.5, 97.5])]

if __name__ == "__main__":
    # a check on the sign: east of the central meridian the grid's north leans west of true north, or the reverse
    one = json.loads((W / "hand-points-561-2026-12-04-spread.json").read_text())
    R = json.loads((W / "refit-561.json").read_text())["rows"]
    first = rows_for(one, [(r["sheet"], r["name"]) for r in R], lambda p: p["view"] == "live")
    k, ci = slope(first)
    two = json.loads((W / "hand-points-561-2026-12-05-round2.json").read_text())
    L = json.loads((W / "aside-561.json").read_text())["click"]
    second = rows_for(two, [(r["sheet"], r["name"]) for r in L], lambda p: p.get("round") == 2)
    out = {"confirming_slope": round(k, 3), "slope_95": [round(v, 3) for v in ci], "pass": bool((ci[0] > 0) and ci[0] <= 1 <= ci[1]),
           "same_sign_sheets": sum(x["fitted_deg"] * x["predicted_deg"] > 0 for x in first), "round_one": first, "round_two_exploratory": second}
    (W / "grid-turn-561.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print({k: v for k, v in out.items() if not k.startswith("round")})
    for key in ("round_one", "round_two_exploratory"):
        print(key)
        for x in sorted(out[key], key=lambda x: x["predicted_deg"]):
            print(f"  {x['name']:22s} predicted {x['predicted_deg']:6.2f}  fitted {x['fitted_deg']:6.2f}  spread {x['spread_m']}")

def rescore_round_two():
    """Second reading of round two, made after the turn test passed: same rule, pixels first turned by the predicted
    angle (no free parameter). The first result stands beside it."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("a", Path(__file__).with_name("aside_fit_561.py")); A = importlib.util.module_from_spec(spec); spec.loader.exec_module(A)
    two = json.loads((W / "hand-points-561-2026-12-05-round2.json").read_text()); out = []
    for s in A.L["click"]:
        q = [p for p in two[s["sheet"]]["pairs"] if p.get("round") == 2]
        g = math.radians(predicted(float(np.mean([p["modern"][0] for p in q])), float(np.mean([p["modern"][1] for p in q]))))
        turned = []
        for p in q:
            u, v = SX * p["pixel"][0], -SY * p["pixel"][1]
            turned.append({"modern": p["modern"], "pixel": [(u * math.cos(g) + v * math.sin(g)) / SX, -(-u * math.sin(g) + v * math.cos(g)) / SY]})
        r = A.fit(turned); first = A.fit(q)
        out.append({"sheet": s["sheet"], "name": s["name"], "ok": r["ok"], "first_ok": first["ok"], "miss_m": r["miss_m"], "first_miss_m": first["miss_m"],
                    "fitted_m_per_px": r["fitted_m_per_px"]})
    return out

if __name__ == "__main__":
    two_turned = rescore_round_two()
    p = W / "grid-turn-561.json"; d = json.loads(p.read_text()); d["round_two_turned"] = two_turned
    p.write_text(json.dumps(d, ensure_ascii=False, indent=1))
    print("round two, turned (second reading):", sum(r["ok"] for r in two_turned), "of", len(two_turned), "pass; first reading", sum(r["first_ok"] for r in two_turned))
    for r in two_turned:
        m = lambda v: f"{np.median(v):5.0f}/{max(v):5.0f}"
        print(f"  {r['name']:20s} first {'pass' if r['first_ok'] else '----'} {m(r['first_miss_m'])}   turned {'pass' if r['ok'] else '----'} {m(r['miss_m'])}")
