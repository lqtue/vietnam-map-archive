#!/usr/bin/env python3
"""Four-corner rebuild, round 4 (C4): round 3 + unprinted outer edges on the nearest 0.5 km (checked on the printed ticks) + Bi-Nhi (W) built.
Rule: docs/research/four-corner-rebuild.md, "Round 4". Local only. Run from the repo root:
  VMA_TILES_R2=1 python3 scripts/indochine100k/four_corner_round4.py ticks   -> four-corner-round4/ticks.json (reads small windows from the tiles host)
  python3 scripts/indochine100k/four_corner_round4.py build | score"""
import io, json, os, sys, contextlib
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
import four_corner_round3 as C
F, R, CORN = C.F, C.R, C.CORN
D = C.W / "four-corner-round4"
TOL_KM, MAXRES, HALF, OUTW, INW = 0.125, 5.0, 60, 30, 20
PARIS, GR = 2.337229167, 0.9
SIDES = {"E": (("top", "NW", "NE"), ("bottom", "SW", "SE")), "N": (("left", "NW", "SW"), ("right", "NE", "SE"))}
SIDES["W"], SIDES["S"] = SIDES["E"], SIDES["N"]


def half(v): return round(v * 2) / 2


def tick(base, x, y, side):
    """tick position along the side, or None. tick_edges_561.tick_x, with the window transposed for the left and right sides."""
    from vma_core import iiif as T
    up, vert = side in ("top", "left"), side in ("left", "right")
    if vert: x, y = y, x                                   # along the side, across it
    a0 = int(x) - HALF; c0 = int(y) - OUTW                 # the old finder uses the same window for both edges
    st = {}
    box = (c0, a0, OUTW + INW, 2 * HALF, OUTW + INW) if vert else (a0, c0, 2 * HALF, OUTW + INW, 2 * HALF)
    img = T.fetch_crop_level0(base, *box, max_workers=4, stats=st)
    if st.get("coverage", 0) < 1.0: return None
    if vert: img = img.transpose(Image.TRANSPOSE)
    g = np.array(img.convert("L"), float)
    lo, hi = OUTW - 15, OUTW + 16
    ny = int(np.median([np.argmin(g[lo:hi, j]) + lo for j in range(g.shape[1])]))
    band = 255 - (g[ny - 14:ny - 4] if up else g[ny + 5:ny + 15])
    col = band.mean(0) - np.median(band.mean(0))
    if col.max() < 15: return None
    col[col < col.max() * 0.4] = 0
    j = int(np.argmax(col)); sl = slice(max(0, j - 4), j + 5)
    return float((np.arange(len(col))[sl] * col[sl]).sum() / col[sl].sum()) + a0


def along_km(side, fr, n=4001):
    """(km along the side, grade of longitude or latitude there) on the unshifted Bonne grid."""
    x0, x1, y0, y1 = fr
    if side in ("top", "bottom"):
        t = np.linspace(x0 - 2, x1 + 2, n); X, Y = t, np.full(n, y1 if side == "top" else y0)
    else:
        t = np.linspace(y0 - 2, y1 + 2, n); X, Y = np.full(n, x0 if side == "left" else x1), t
    lon, lat = R.G.INV.transform(X * 1000, Y * 1000)
    return t, (np.asarray(lon) - PARIS) / GR if side in ("top", "bottom") else np.asarray(lat) / GR


def sheets():
    C.setup()
    un = json.loads((C.D / "printed-reads.json").read_text())["unprinted_in_window"]
    fr = {r["id"]: r["frame_km"] for r in json.loads((C.D / "build-c3.json").read_text())["rows"]}
    P, _ = C.corners_pixel()
    return [(s, C.S.SHEETS[s]["name"], un[C.S.SHEETS[s]["name"]], fr[s], P[s]) for s in sorted(P) if C.S.SHEETS[s]["name"] in un]


def ticks():
    assert os.environ.get("VMA_TILES_R2")
    D.mkdir(exist_ok=True); out = {}
    for sid, name, e, fr, P in sheets():
        pub = fr[C.SIDE_IDX[e]]; rec = dict(name=name, edge=e, published=pub, rounded=half(pub), sides={})
        for side, a, b in SIDES[e]:
            ax = 0 if side in ("top", "bottom") else 1
            t, g = along_km(side, fr)
            ka, kb = (fr[0], fr[1]) if ax == 0 else (fr[3], fr[2])
            px, km = [], []
            for gg in np.arange(np.ceil(g.min() * 10), np.floor(g.max() * 10) + 1) / 10:
                k = float(np.interp(gg, g if g[0] < g[-1] else g[::-1], t if g[0] < g[-1] else t[::-1])); f = (k - ka) / (kb - ka)
                if not 0.015 < f < 0.985: continue
                q = np.array(P[a]) + f * (np.array(P[b]) - np.array(P[a]))
                v = tick(f"https://iiif.maparchive.vn/iiif/{sid}", q[0], q[1], side)
                if v is not None: px.append(v); km.append(k)
            s = dict(ticks=len(px))
            if len(px) >= 3:
                m, c = np.polyfit(px, km, 1); res = np.abs((np.array(km) - (m * np.array(px) + c)) / m).max()
                outer, inner = (b, a) if e in ("E", "S") else (a, b)
                known = {"E": fr[0], "W": fr[1], "S": fr[3], "N": fr[2]}[e]
                s.update(max_res_px=round(float(res), 1), outer_km=round(float(m * P[outer][ax] + c), 3), control_miss_m=round(float(m * P[inner][ax] + c - known) * 1000))
                s["counts"] = bool(res <= MAXRES and abs(s["control_miss_m"]) <= TOL_KM * 1000)
            rec["sides"][side] = s
        ok = [s["outer_km"] for s in rec["sides"].values() if s.get("counts")]
        rec["tick_km"] = round(float(np.mean(ok)), 3) if ok else None
        rec["verdict"] = "not checked" if not ok else "confirmed" if abs(rec["tick_km"] - rec["rounded"]) <= TOL_KM else "contradicted"
        out[sid] = rec; print(name, e, pub, "->", rec["rounded"], "ticks", rec["tick_km"], rec["verdict"], rec["sides"], flush=True)
    (D / "ticks.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))


def build():
    T = json.loads((D / "ticks.json").read_text()); bad = [r["name"] for r in T.values() if r["verdict"] == "contradicted"]
    drop = len(bad) > 3
    old = C.frame_km
    byname = {r["name"]: r for r in T.values()}
    def frame_km(sid, name, reads, log):
        fr, why = old(sid, name, reads, log)
        r = byname.get(name)
        if r and not drop and r["verdict"] != "contradicted": fr[C.SIDE_IDX[r["edge"]]] = r["rounded"]
        return fr, why
    reads = (C.D / "printed-reads.json").read_text()
    C.frame_km = frame_km; C.D = D; (D / "printed-reads.json").write_text(reads)
    C.build(); print("contradicted", bad, "dropped for all" if drop else "")


def score():
    C.D = D; C.score()


if __name__ == "__main__":
    {"ticks": ticks, "build": build, "score": score}[sys.argv[1]]()
