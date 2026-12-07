#!/usr/bin/env python3
"""1st edition (series 325): Vientiane Ban Keun and Ron (W) by their printed grade crossings.
Rule: docs/research/place-61-325.md, "The last 4". Same click page as place_61_325.py, own points file, cap 20, port 8824.

    python3 last4_325.py serve      # click page
    python3 last4_325.py fit        # leave-one-out test -> last4/fit.json"""
import json, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
import place_61_325 as pl

R = HERE.parents[2] / "work/indochine-100k/last4"
IDS = {"d1704060", "130371ca"}
# line values printed on the sheets; fractions only aim the first window
pl.OVERRIDE["d1704060"] = dict(lon=[(111.2, .045), (111.4, .335), (111.6, .62), (111.8, .91)],
                               lat=[(19.8, .934), (20.0, .72), (20.2, .50), (20.4, .287), (20.6, .066)])
pl.OVERRIDE["130371ca"] = dict(lon=[(115.0, .304), (115.2, .63), (115.4, .955)], lat=[(19.6, .72), (19.8, .40), (20.0, .08)])
pl.POINTS, pl.MAXPTS, pl.PORT = R / "points.json", 20, 8824
_load = pl.load_all


def load_all():
    out = []
    for o in json.loads((pl.W / "list.json").read_text()):
        if o["id"][:8] in IDS:
            o = dict(o, box=pl.geo_boxes()[f"325:{o['number']}:{o['half']}" if o["half"] in ("W", "E") else f"325:{o['number']}"],
                     size=json.loads((pl.W / "pictures" / f"{o['id']}.size").read_text()))
            out.append(o)
    return out


pl.load_all = load_all


def seed():
    """Vientiane's 6 December crossings (current and older set, one per value) carried over; frames not asked."""
    old = json.loads((pl.W / "points.json").read_text())["sheets"]
    P = {"sheets": {}, "log": []}
    for o in load_all():
        rec = {"name": o["name"], "pairs": [], "skipped": [], "done": False, "frame_done": True}
        src = old.get(o["id"], {})
        seen = set()
        for p in src.get("pairs", []) + [q for s in src.get("old", []) for q in s["pairs"]]:
            k = tuple(p["g"])
            if k not in seen:
                seen.add(k); rec["pairs"].append(dict(p, carried="2026-12-06"))
        P["sheets"][o["id"]] = rec
    if not pl.POINTS.exists():
        pl.save(P)
    print({v["name"]: len(v["pairs"]) for v in P["sheets"].values()})


def fit():
    import place_grid_325 as pg
    P = json.loads(pl.POINTS.read_text())["sheets"]
    out = {}
    for sid, rec in P.items():
        pr = rec["pairs"]
        X = np.array([[p["px"][0], p["px"][1], 1] for p in pr], float)
        Y = np.array([pg.km(p["lon"], p["lat"]) for p in pr])
        loo = []
        for i in range(len(pr)):
            m = np.ones(len(pr), bool); m[i] = False
            A = np.linalg.lstsq(X[m], Y[m], rcond=None)[0]
            loo.append(float(np.hypot(*(X[i] @ A - Y[i])) * 1000))
        nm, na = len({p["g"][0] for p in pr}), len({p["g"][1] for p in pr})
        ok = len(pr) >= 6 and nm >= 3 and na >= 3 and max(loo) <= 150
        out[sid] = dict(name=rec["name"], crossings=len(pr), meridians=nm, parallels=na,
                        loo_m=[round(v) for v in loo], loo_median_m=round(float(np.median(loo))), loo_max_m=round(max(loo)),
                        status="pass" if ok else "fail", g=[p["g"] for p in pr])
        print(rec["name"], len(pr), nm, na, "LOO median", out[sid]["loo_median_m"], "max", out[sid]["loo_max_m"], out[sid]["status"])
    (R / "fit.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    if sys.argv[1] == "serve":
        seed(); pl.serve()
    else:
        {"seed": seed, "fit": fit}[sys.argv[1]]()
