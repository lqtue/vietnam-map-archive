#!/usr/bin/env python3
"""1st edition (series 325): dry run of the live change for every locally placed sheet. Writes nothing to the site.
Placement = the local one (join2_325.placements: picture px -> Bonne km, first order), moved +480 m east, -26 m north
(the shift fixed in advance, first-edition-325.md). Compared with the live annotation read by first_325_live.mjs.
Each sheet's change is the ground distance, at the 4 frame corners, between where live puts them and where the
candidate does. Annotation shape for later: 5 x 5 points through the placement, thin-plate spline.

    python3 dryrun_325.py      -> work/indochine-100k/dryrun-325/report.json"""
import json, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
import join2_325 as j2, place_grid_325 as pg, blind_561 as B

ROOT = HERE.parents[2] / "work/indochine-100k"
OUT = ROOT / "dryrun-325"
SHIFT = (480.0, -26.0)


def shift(lon, lat):
    return lon + SHIFT[0] / (111320 * np.cos(np.radians(lat))), lat + SHIFT[1] / 110574


def main():
    live = json.loads((ROOT / "first-325/live.json").read_text())
    rows = {r["id"]: r for r in live["first"]}
    P = j2.placements()
    out = []
    for sid, d in P.items():
        gk = d["gk"]
        X = np.array([[g[0][0], g[0][1], 1] for g in gk], float)          # full-size px
        K = np.array([g[1] for g in gk], float)
        A = np.linalg.lstsq(X, K, rcond=None)[0]                         # px -> km
        Ai = np.linalg.lstsq(np.c_[K, np.ones(len(K))], X[:, :2], rcond=None)[0]   # km -> px
        x0, x1, y0, y1 = d["rect"]
        frame_km = np.array([[x0, y1], [x1, y1], [x1, y0], [x0, y0]])
        frame_px = np.c_[frame_km, np.ones(4)] @ Ai
        cand = np.array([shift(*pg.ll(*k)) for k in frame_km])
        r = rows[sid]
        rec = dict(id=sid, name=d["name"], status=r["status"], live_georef=bool(r["is_georeferenced"]),
                   frame_px=frame_px.round().tolist(), frame_lonlat=cand.round(6).tolist())
        ann = live["ann"].get(sid)
        if ann:
            lv = B.warp(ann)(frame_px)
            dm = np.hypot((lv[:, 0] - cand[:, 0]) * 111320 * np.cos(np.radians(cand[:, 1])), (lv[:, 1] - cand[:, 1]) * 110574)
            rec.update(change_m=[round(float(v)) for v in dm], change_median_m=round(float(np.median(dm))), change_max_m=round(float(dm.max())))
        out.append(rec)
    OUT.mkdir(exist_ok=True)
    (OUT / "report.json").write_text(json.dumps({"read_at": live["read_at"], "shift_m": SHIFT, "sheets": out}, indent=1, ensure_ascii=False))
    lv = [o for o in out if "change_m" in o]
    new = [o for o in out if "change_m" not in o]
    med = np.array([o["change_median_m"] for o in lv])
    print("sheets", len(out), "| live placed", len(lv), "| new", len(new), "| status", {s: sum(o["status"] == s for o in out) for s in {o["status"] for o in out}})
    print("change at corners on live sheets: median", np.median(med), "p90", np.percentile(med, 90), "max", med.max())
    for lim in (300, 600, 1000, 5000):
        print(f"  over {lim} m:", int((med > lim).sum()))
    for o in sorted(lv, key=lambda o: -o["change_median_m"])[:15]:
        print("  ", o["name"], o["change_median_m"], o["change_max_m"])
    unplaced = [r["name"] for r in live["first"] if r["id"] not in P]
    print("not in the dry run:", unplaced)


if __name__ == "__main__":
    main()
