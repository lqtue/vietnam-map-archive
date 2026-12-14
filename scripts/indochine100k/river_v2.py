"""Variants of the river check, chosen by split-half repeatability (rule: docs/research/river-v2.md).
  PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/indochine100k/river_v2.py
Run from the vma-indochine root. Local data only."""
import json, subprocess
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from scipy.signal import fftconvolve
import river_check as RC
import river_sweep as RS

M, B, RT, R, CELL = RC.M, RC.B, RC.RT, RC.R, RC.CELL
ST, NEAR = RS.ST, RS.NEAR
V = dict(base=dict(g=3), A=dict(g=3, sub=True), B=dict(g=4, sub=True), C=dict(g=3, sub=True, clean=True),
         D=dict(g=3, sub=True, banks=True), E=dict(g=4, sub=True, clean=True, banks=True))

def banks():
    """Outlines of today's OSM water bodies (river banks, lakes, reservoirs) as grid-metre lines."""
    import pyogrio
    out = []
    for c, pbf in (("vn", "vn/vietnam-latest"), ("la", "laos/laos-latest"), ("kh", "cambodia/cambodia-latest")):
        f = RC.W / f"banks-{c}.gpkg"
        if not f.exists():
            subprocess.run(["ogr2ogr", "-f", "GPKG", str(f), str(Path.home() / f"Work/Data/osm/{pbf}.osm.pbf"), "multipolygons", "-where", "natural='water'"], check=True)
        for geom in pyogrio.read_dataframe(f, columns=[]).geometry:
            for part in getattr(geom, "geoms", [geom]):
                xy = np.asarray(part.exterior.coords)
                if len(xy) > 3: out.append(RT.bonne(xy[:, :2]))
    return out

def signal(blue, inside, clean):
    fine = blue - ndi.gaussian_filter(blue, ST["detail"]); fine = np.where(inside, np.clip(fine, 0, None), 0).astype(np.float32)
    if clean:                                   # drop components whose longest side is under 10 cells (300 m)
        lab, n = ndi.label(fine > .03, structure=np.ones((3, 3)))
        keep = np.zeros(n + 1, bool)
        for k, (ys, xs) in enumerate(ndi.find_objects(lab), 1): keep[k] = max(ys.stop - ys.start, xs.stop - xs.start) >= 10
        fine = np.where(ndi.binary_dilation(keep[lab]), fine, 0).astype(np.float32)
    return fine

def windows(fine, inside, ref, g, sub, share=1.0):
    ny, nx = fine.shape; out = []; scale = share * 9 / (g * g)
    for i in range(g):
        for j in range(g):
            ys, xs = slice(i * ny // g, (i + 1) * ny // g), slice(j * nx // g, (j + 1) * nx // g)
            a, m = fine[ys, xs], inside[ys, xs]; r = ref[ys.start:ys.stop + 2 * R, xs.start:xs.stop + 2 * R]
            if m.mean() < .5 or (a > .03).sum() < 300 * scale or (r > .02).sum() < 1500 * 9 / (g * g): continue
            a = np.where(m, a - a[m].mean(), 0).astype(np.float32)
            num = fftconvolve(r, a[::-1, ::-1], mode="valid"); one = np.ones_like(a)
            s1 = fftconvolve(r, one, mode="valid"); s2 = fftconvolve(r * r, one, mode="valid")
            c = num / (np.sqrt(np.clip(s2 - s1 * s1 / a.size, 1e-6, None)) * np.sqrt((a * a).sum()) + 1e-9)
            py, px = np.unravel_index(c.argmax(), c.shape); yy, xx = np.mgrid[0:c.shape[0], 0:c.shape[1]]
            if c[py, px] <= 0 or c[py, px] < ST["clear"] * c[np.hypot(yy - py, xx - px) * CELL > 300].max(): continue
            fy, fx = float(py), float(px)
            if sub and 0 < py < c.shape[0] - 1 and 0 < px < c.shape[1] - 1:        # parabola through the peak and its neighbours
                for axis, (lo, hi) in enumerate(((c[py - 1, px], c[py + 1, px]), (c[py, px - 1], c[py, px + 1]))):
                    den = lo - 2 * c[py, px] + hi
                    if den < 0:
                        d = float(np.clip(.5 * (lo - hi) / den, -.5, .5))
                        if axis == 0: fy += d
                        else: fx += d
            out.append(((R - fx) * CELL, (fy - R) * CELL))
    return out

class Sheet:
    def __init__(self, ann, pic, lines, box):
        self.blue, self.inside, self.origin = RC.on_ground(ann, pic)
        x0, y1 = self.origin; ny, nx = self.blue.shape
        near = np.where((box[:, 0] < x0 + nx * CELL + 4000) & (box[:, 2] > x0 - 4000) & (box[:, 1] < y1 + 4000) & (box[:, 3] > y1 - ny * CELL - 4000))[0]
        self.lines, self.box = [lines[i] for i in near], box[near]
        self.cache = {}

    def ref(self, banked, move=(0, 0)):
        move = np.array(move, float); ny, nx = self.blue.shape; L, bx = banked
        x0, y1 = self.origin
        near = np.where((bx[:, 0] < x0 + nx * CELL + 4000) & (bx[:, 2] > x0 - 4000) & (bx[:, 1] < y1 + 4000) & (bx[:, 3] > y1 - ny * CELL - 4000))[0] if len(L) else []
        lines = self.lines + [L[i] for i in near]
        if not lines: return np.zeros((ny + 2 * R, nx + 2 * R), np.float32)
        boxes = np.vstack([self.box.reshape(-1, 4), bx[near].reshape(-1, 4)])
        return ndi.gaussian_filter(RC.draw_lines([l - move for l in lines], boxes - np.tile(move, 2), self.origin, self.blue.shape), ST["blur"])

    def answer(self, v, extra, move=(0, 0), half=None):
        cfg = V[v]; key = (cfg.get("clean", False), cfg.get("banks", False), tuple(move))
        if key not in self.cache:
            self.cache[key] = (signal(self.blue, self.inside, cfg.get("clean", False)), self.ref(extra if cfg.get("banks") else ([], np.zeros((0, 4))), move))
        fine, ref = self.cache[key]
        if half is not None:
            yy, xx = np.indices(fine.shape); fine = np.where(((yy // 100) + (xx // 100)) % 2 == half, fine, 0).astype(np.float32)
        return RS.verdict(windows(fine, self.inside, ref, cfg["g"], cfg.get("sub", False), 1.0 if half is None else .5))

def main():
    out = RC.W / "v2.json"; assert not out.exists(), "scored once"
    L, lines, box, pics = RS.load()
    bl = banks(); extra = (bl, np.array([[*l.min(0), *l.max(0)] for l in bl]))
    print("water-body outlines", len(bl), flush=True)
    seen = json.loads((M.ROOT / "live-compare/live-on-clicks.json").read_text())
    held = {(r["name"], r["ed"]) for r in json.loads((RC.W / "score.json").read_text())["held"]}
    fresh = {r["sheet"] for r in json.loads((RC.W / "sweep-test.json").read_text())["rows"]}
    tune = [r for r in seen if r["sheet"] in pics and r["sheet"] not in fresh and (r["name"], r["ed"]) not in held]
    judge = [r for r in seen if r["sheet"] in pics and (r["sheet"] in fresh or (r["name"], r["ed"]) in held)]
    print("tune", len(tune), "judge", len(judge), flush=True)
    dist = lambda a, b: None if a is None or b is None else float(np.hypot(*(a - b)))
    table = {v: dict(split=[], whole=0) for v in V}
    for n, r in enumerate(tune, 1):
        s = Sheet(L[r["ed"]]["ann"][r["sheet"]], pics[r["sheet"]], lines, box)
        for v in V:
            table[v]["whole"] += s.answer(v, extra) is not None
            d = dist(s.answer(v, extra, half=0), s.answer(v, extra, half=1))
            if d is not None: table[v]["split"].append(d)
        if n % 10 == 0: print("tune", n, flush=True)
    summ = {v: dict(whole=t["whole"], split_n=len(t["split"]), split_median=float(np.median(t["split"])) if t["split"] else None) for v, t in table.items()}
    for v, x in summ.items(): print("tune", v, x, flush=True)
    ok = [v for v in V if summ[v]["whole"] >= summ["base"]["whole"] - 2 and summ[v]["split_median"] is not None]
    best = min(ok, key=lambda v: summ[v]["split_median"])
    print("chosen", best, flush=True)
    pts = {}
    for folder in ("blind-561", "harm-test-325", "grid-test-325", "blind-mixed", "blind-print"):
        for sid, v in json.loads((M.ROOT / folder / "points.json").read_text())["sheets"].items():
            if len(v["pairs"]) >= 2: pts[sid] = v["pairs"]
    rng = np.random.default_rng(1000); rows = []
    for n, r in enumerate(judge, 1):
        sid = r["sheet"]; ann = L[r["ed"]]["ann"][sid]; s = Sheet(ann, pics[sid], lines, box)
        p = pts[sid]; pix = np.array([x["pixel"] for x in p], float); lat, lon = np.array([x["modern"] for x in p], float).T
        click = np.median(RT.bonne(B.warp(ann)(pix)) - RT.bonne(np.c_[lon, lat]), 0)
        a = rng.uniform(0, 2 * np.pi); move = tuple(1000 * np.array([np.cos(a), np.sin(a)]))
        row = dict(name=r["name"], ed=r["ed"])
        for v in dict.fromkeys(("base", best)):
            e = s.answer(v, extra); moved = None if e is None else s.answer(v, extra, move=move)
            row[v] = dict(est=None if e is None else [round(float(x), 1) for x in e], split=dist(s.answer(v, extra, half=0), s.answer(v, extra, half=1)),
                          click=None if e is None else dist(e, click), recovered=None if e is None else bool(moved is not None and np.hypot(*(moved - e - move)) <= 150))
        rows.append(row)
        if n % 20 == 0: print("judge", n, flush=True)
    def both(field):
        x = [(r["base"][field], r[best][field]) for r in rows if r["base"][field] is not None and r[best][field] is not None]
        return np.array(x, float)
    sp, cl = both("split"), both("click")
    ans = {v: sum(r[v]["est"] is not None for r in rows) for v in ("base", best)}
    rec = [r[best]["recovered"] for r in rows if r[best]["recovered"] is not None]
    res = dict(chosen=best, judged=len(rows), answers=ans, split_pairs=len(sp), split_median_base=float(np.median(sp[:, 0])), split_median_chosen=float(np.median(sp[:, 1])),
               click_pairs=len(cl), click_median_base=float(np.median(cl[:, 0])), click_median_chosen=float(np.median(cl[:, 1])), moved_recovered=int(sum(rec)), moved_of=len(rec))
    res["marks"] = [bool(res["split_median_chosen"] <= .75 * res["split_median_base"]), bool(ans[best] >= ans["base"] - 3),
                    bool(res["click_median_chosen"] <= res["click_median_base"] + 5), bool(rec and sum(rec) >= .8 * len(rec))]
    res["verdict"] = "adopt" if best != "base" and all(res["marks"]) else "keep base"
    out.write_text(json.dumps(dict(result=res, tune=summ, rows=rows), indent=1, ensure_ascii=False))
    print(json.dumps(res, indent=1))

if __name__ == "__main__":
    main()
