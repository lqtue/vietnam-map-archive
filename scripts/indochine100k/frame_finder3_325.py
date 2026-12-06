#!/usr/bin/env python3
"""1st edition (series 325), corner finder v3 = v2 plus "no answer".
v2 (frame_finder2_325.py) failed its blind test on whole sheets (no frame found, or a wrong frame), not on stray corners.
v3 answers only when the four corners make the standard frame: width/height 0.750 (standard sheets measure 0.746-0.752)
with both pairs of opposite sides equal; otherwise the sheet goes to a person. Exemplars: clicked corners of other sheets.

    python3 frame_finder3_325.py loso      # development: the 51 clicked sheets, one left out at a time"""
import json, sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import frame_finder_325 as v1
import frame_finder2_325 as v2

W, CORNERS = v1.W, v2.CORNERS
RATIO, RATIO_TOL, SIDE_TOL = 0.750, 0.006, 0.004     # w/h, and |opposite sides differ| / side


def shape_ok(c):
    tl, tr, br, bl = (np.array(c[k], float) for k in CORNERS)
    top, bot, lef, rig = (np.linalg.norm(a - b) for a, b in ((tr, tl), (br, bl), (bl, tl), (br, tr)))
    w, h = (top + bot) / 2, (lef + rig) / 2
    return (abs(w / h - RATIO) <= RATIO_TOL and abs(top - bot) <= SIDE_TOL * w and abs(lef - rig) <= SIDE_TOL * h)


def find(sid, d, exemplars, R=20, r=30):
    g = v1.find(W / "pictures" / f"{sid}.jpg", v1.HALF[sid])
    if not g:
        return None
    out = {c: [float(v) for v in v2.refine(d, g[c], exemplars[c], R, r)[0]] for c in CORNERS}
    return out if shape_ok(out) else None


def loso():
    P = json.loads((W / "points.json").read_text())["sheets"]
    ids = [s for s, r in P.items() if len(r.get("frame", {})) == 4]
    D = {i: v2.dark(i) for i in ids}
    ex = {i: {c: v2.patch(D[i], *P[i]["frame"][c], 30) for c in CORNERS} for i in ids}
    ans, errs, ok, truth_std = 0, [], 0, 0
    for i in ids:
        pool = {c: [ex[j][c] for j in ids if j != i and ex[j][c] is not None] for c in CORNERS}
        f = find(i, D[i], pool)
        std = shape_ok(P[i]["frame"])
        truth_std += std
        if f is None:
            print(f"{P[i]['name'][:22]:22} no answer {'(standard frame)' if std else '(odd frame)'}")
            continue
        e = [float(np.hypot(*(np.array(f[c]) - P[i]["frame"][c]))) for c in CORNERS]
        ans += 1; errs += e; ok += all(v <= 50 for v in e)
        print(f"{P[i]['name'][:22]:22} {[round(v) for v in e]}")
    e = np.array(errs)
    print(f"answered {ans} of {len(ids)} (standard frames by the clicks: {truth_std}); on answered: median {np.median(e):.1f} px, "
          f"p90 {np.percentile(e, 90):.1f}, max {e.max():.0f}; all 4 within 50: {ok} of {ans}")


if __name__ == "__main__":
    {"loso": loso}[sys.argv[1]]()
