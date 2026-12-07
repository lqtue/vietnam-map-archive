#!/usr/bin/env python3
"""1st edition (series 325): place the 7 odd-frame sheets by the km printed at their frame corners.
Rule: place-61-325.md ('The 7 odd frames'). Local only: writes offgrid-325/odd7/place.json.

    python3 odd7_325.py place"""
import json, sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import place_grid_325 as pg
import join2_325 as j2

ROOT = pg.ROOT
O = ROOT / "offgrid-325"
CORNERS = pg.CORNERS


def place():
    lab = json.loads((O / "odd7/labels.json").read_text())
    fr = {k: v["frame"] for k, v in json.loads((ROOT / "v3-test-325/points.json").read_text())["sheets"].items()}
    fr.update({k: v["frame"] for k, v in json.loads((O / "click/points.json").read_text())["sheets"].items()})
    live = json.loads((ROOT / "first-325/live.json").read_text())
    names = {s["id"]: s["name"] for s in live["first"]}
    ids = {n: k for k, n in names.items() if n in lab}
    P = j2.placements()
    rows = []
    for name, sid in ids.items():
        f = fr[sid]
        feats = live["ann"][sid]["items"][0]["body"]["features"]
        cx, cy = np.mean([pg.km(*ft["geometry"]["coordinates"]) for ft in feats], 0)
        sx, sy = (1 if cx > 0 else -1), (1 if cy > 0 else -1)
        kmc = {c: [sx * lab[name][c][0], sy * lab[name][c][1]] for c in CORNERS}
        X = np.array([[*f[c], 1] for c in CORNERS], float); Y = np.array([kmc[c] for c in CORNERS])
        M = np.linalg.lstsq(X, Y, rcond=None)[0]
        resid = float(np.abs(X @ M - Y).max() * 1000)
        tl, tr, br, bl = (np.array(f[c]) for c in CORNERS)
        pr = ((np.linalg.norm(tr - tl) + np.linalg.norm(br - bl)) / 2) / ((np.linalg.norm(bl - tl) + np.linalg.norm(br - tr)) / 2)
        xs, ys = [k[0] for k in kmc.values()], [k[1] for k in kmc.values()]
        kr = (max(xs) - min(xs)) / (max(ys) - min(ys))
        rect = (min(xs), max(xs), min(ys), max(ys))
        overl = []
        for oid, o in P.items():
            r = o["rect"]
            ax = max(0, min(rect[1], r[1]) - max(rect[0], r[0])); ay = max(0, min(rect[3], r[3]) - max(rect[2], r[2]))
            if ax * ay > 1:
                overl.append((o["name"], round(ax, 1), round(ay, 1)))
        mv = [float(np.hypot(*(np.array([*np.array(ft["properties"]["resourceCoords"]) / 2, 1]) @ M - np.array(pg.km(*ft["geometry"]["coordinates"]))))) for ft in feats]
        held = []
        if abs(kr / pr - 1) > 0.02:
            held.append(f"1 size: printed {kr:.3f} vs frame {pr:.3f}")
        if resid > 150:
            held.append(f"2 residual {resid:.0f} m")
        rows.append(dict(id=sid, name=name, rect_km=rect, size_km=[round(max(xs) - min(xs), 1), round(max(ys) - min(ys), 1)],
                         ratio_printed=round(kr, 3), ratio_frame=round(pr, 3), resid_m=round(resid), held=held, overlaps=overl,
                         live_corner_move_km=[round(float(np.median(mv)), 2), round(max(mv), 2)],
                         gcps=[dict(px=[2 * f[c][0], 2 * f[c][1]], km=kmc[c], lonlat=list(pg.ll(*kmc[c]))) for c in CORNERS]))
    (O / "odd7/place.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False))
    for r in rows:
        print(r["name"], r["size_km"], r["ratio_printed"], r["ratio_frame"], r["resid_m"], "m", r["held"], "move", r["live_corner_move_km"], "overlaps", r["overlaps"])


if __name__ == "__main__":
    {"place": place}[sys.argv[1]]()
