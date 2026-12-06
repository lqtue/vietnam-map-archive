#!/usr/bin/env python3
"""1st edition (series 325), corner finder v2: v1's guess, then a search near it for a patch like a clicked corner
(the km hook "150 K / 600 K" with its tip on the corner, or the plain corner of the thin lines).
Exemplars are the patches around Tuệ's corner clicks on other sheets (never the sheet being scored).
Development only so far: leave-one-sheet-out on the 29 clicked sheets (17 dev + 12 spent test).
v1 (frame_finder_325.py) stays frozen; its blind test failed the median bar (8.1 px against 8).

    python3 frame_finder2_325.py loso [R] [HALFW]   # development (frozen at R=20, HALFW=30)
    python3 frame_finder2_325.py test               # once, on corner-test2.json, after Tuệ's clicks; exemplars = the 29"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.signal import fftconvolve

sys.path.insert(0, str(Path(__file__).resolve().parent))
import frame_finder_325 as v1

W = v1.W
CORNERS = ["top left", "top right", "bottom right", "bottom left"]


def dark(sid):
    im = np.asarray(Image.open(W / "pictures" / f"{sid}.jpg").convert("L"), float)
    return np.clip(np.median(im) - im, 0, None)


def patch(d, x, y, r):
    x, y = int(round(x)), int(round(y))
    if x - r < 0 or y - r < 0 or x + r + 1 > d.shape[1] or y + r + 1 > d.shape[0]:
        return None
    return d[y - r:y + r + 1, x - r:x + r + 1]


def ncc_map(win, t):
    """Normalised cross-correlation of template t at every valid place in win."""
    t = t - t.mean()
    tn = np.sqrt((t ** 2).sum())
    if tn == 0:
        return None
    num = fftconvolve(win, t[::-1, ::-1], mode="valid")
    ones = np.ones_like(t)
    s1 = fftconvolve(win, ones, mode="valid")
    s2 = fftconvolve(win ** 2, ones, mode="valid")
    var = np.clip(s2 - s1 ** 2 / t.size, 1e-6, None)
    return num / (np.sqrt(var) * tn)


def refine(d, guess, exemplars, R, r):
    """Best match of any exemplar within R px of guess. Returns (xy, score) or (guess, None)."""
    gx, gy = int(round(guess[0])), int(round(guess[1]))
    x0, y0 = max(0, gx - R - r), max(0, gy - R - r)
    win = d[y0:gy + R + r + 1, x0:gx + R + r + 1]
    best = (None, -1)
    for t in exemplars:
        if t.shape[0] > win.shape[0] or t.shape[1] > win.shape[1]:
            continue
        m = ncc_map(win, t)
        if m is None:
            continue
        i = np.unravel_index(np.argmax(m), m.shape)
        if m[i] > best[1]:
            best = ((x0 + i[1] + r, y0 + i[0] + r), float(m[i]))
    return best if best[0] is not None else (tuple(guess), None)


def loso(R=20, r=30, thr=0.0):
    P = json.loads((W / "points.json").read_text())["sheets"]
    ids = json.loads((W / "corner-dev.json").read_text()) + json.loads((W / "corner-test.json").read_text())
    ids = [i for i in ids if len(P[i].get("frame", {})) == 4]
    D = {i: dark(i) for i in ids}
    ex = {i: {c: patch(D[i], *P[i]["frame"][c], r) for c in CORNERS} for i in ids}
    e1, e2, ok1, ok2 = [], [], 0, 0
    for i in ids:
        g = v1.find(W / "pictures" / f"{i}.jpg", v1.HALF[i])
        row1, row2 = [], []
        for c in CORNERS:
            truth = np.array(P[i]["frame"][c])
            pool = [ex[j][c] for j in ids if j != i and ex[j][c] is not None]
            xy, s = refine(D[i], g[c], pool, R, r)
            if s is not None and s < thr:
                xy = g[c]
            row1.append(float(np.hypot(*(np.array(g[c]) - truth))))
            row2.append(float(np.hypot(*(np.array(xy) - truth))))
        e1 += row1; e2 += row2
        ok1 += all(v <= 50 for v in row1); ok2 += all(v <= 50 for v in row2)
        print(P[i]["name"], [round(v) for v in row1], "->", [round(v) for v in row2])
    for tag, e, ok in (("v1", e1, ok1), ("v2", e2, ok2)):
        e = np.array(e)
        print(f"{tag}: median {np.median(e):.1f} px; p90 {np.percentile(e, 90):.1f}; all 4 within 50: {ok} of {len(ids)}")


def test(R=20, r=30):
    P = json.loads((W / "points.json").read_text())["sheets"]
    train = json.loads((W / "corner-dev.json").read_text()) + json.loads((W / "corner-test.json").read_text())
    ids = [i for i in json.loads((W / "corner-test2.json").read_text()) if len(P[i].get("frame", {})) == 4]
    ex = {c: [p for j in train for p in [patch(dark(j), *P[j]["frame"][c], r)] if p is not None] for c in CORNERS}
    errs, ok, rows = [], 0, []
    for i in ids:
        d, g = dark(i), v1.find(W / "pictures" / f"{i}.jpg", v1.HALF[i])
        e = [float(np.hypot(*(np.array(refine(d, g[c], ex[c], R, r)[0]) - P[i]["frame"][c]))) if g else 999.0
             for c in CORNERS]   # no v1 guess: a miss on every corner, as v1's own score counts it
        errs += e; ok += all(v <= 50 for v in e); rows.append((P[i]["name"], [round(v) for v in e]))
        print(*rows[-1])
    e = np.array(errs)
    res = dict(sheets=len(ids), median=float(np.median(e)), p90=float(np.percentile(e, 90)), all4_50=ok, rows=rows)
    res["pass"] = bool(res["median"] <= 8 and res["p90"] <= 30 and ok >= 0.9 * len(ids))
    (W / "corner-test2-score.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    print(f"sheets {len(ids)}; median {res['median']:.1f} px; p90 {res['p90']:.1f}; all 4 within 50: {ok}")
    print("PASS" if res["pass"] else "FAIL")


if __name__ == "__main__":
    if sys.argv[1] == "loso":
        loso(*(int(a) for a in sys.argv[2:4]))
    elif sys.argv[1] == "test":
        test()
