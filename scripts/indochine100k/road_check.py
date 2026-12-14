"""Roads as a second signal (rule: docs/research/road-check.md).
  PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/indochine100k/road_check.py osm | selftest | score | sweep
Run from the vma-indochine root. Local data only."""
import collections, json, re, subprocess, sys
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from matplotlib.path import Path as MP
from PIL import Image
import river_check as RC
import river_sweep as RS
import river_v2 as V2

M, B, RT, R, CELL = RC.M, RC.B, RC.RT, RC.R, RC.CELL
ST = RS.ST
CLASSES = dict(main=("trunk", "primary", "secondary", "tertiary"), wider=("trunk", "primary", "secondary", "tertiary", "unclassified"))
VARIANTS = [(ink, roads) for ink in ("dark", "red", "both") for roads in ("main", "wider")]

def osm():
    where = "highway IN (" + ",".join(f"'{c}'" for c in CLASSES["wider"]) + ")"
    for c, pbf in (("vn", "vn/vietnam-latest"), ("la", "laos/laos-latest"), ("kh", "cambodia/cambodia-latest")):
        subprocess.run(["ogr2ogr", "-f", "GPKG", str(RC.W / f"roads-{c}.gpkg"), str(Path.home() / f"Work/Data/osm/{pbf}.osm.pbf"), "lines", "-where", where, "-overwrite"], check=True)

def roads():
    """class set -> (lines in grid metres, their boxes)."""
    import pyogrio
    lines, cls = [], []
    for f in sorted(RC.W.glob("roads-*.gpkg")):
        g = pyogrio.read_dataframe(f, columns=["highway"])
        for geom, h in zip(g.geometry, g.highway):
            xy = np.asarray(geom.coords)
            if len(xy) > 1: lines.append(RT.bonne(xy[:, :2])); cls.append(h)
    out = {}
    for name, keep in CLASSES.items():
        sel = [l for l, h in zip(lines, cls) if h in keep]
        out[name] = (sel, np.array([[*l.min(0), *l.max(0)] for l in sel]))
    return out

def ground_rgb(ann, pic):
    """river_check.on_ground, all three colours: (r, g, b on the ground grid, inside-frame mask, origin)."""
    item = ann["items"][0]; warp = B.warp(ann)
    poly = np.array([p.split(",") for p in re.search(r'points="([^"]+)"', item["target"]["selector"]["value"]).group(1).split()], float)
    full = item["target"]["source"]["width"]
    lo, hi = poly.min(0), poly.max(0); u, v = np.meshgrid(np.linspace(lo[0], hi[0], 12), np.linspace(lo[1], hi[1], 12))
    px = np.stack([u.ravel(), v.ravel()], 1); xy = RT.bonne(warp(px)); mid, sc = xy.mean(0), 2e4
    back = np.linalg.lstsq(RC.terms((xy - mid) / sc), px, rcond=None)[0]
    assert np.abs(RC.terms((xy - mid) / sc) @ back - px).max() < 40, "inverse fit poor"
    ring = RT.bonne(warp(poly)); x0, y0 = ring.min(0); x1, y1 = ring.max(0)
    nx, ny = int((x1 - x0) / CELL) + 1, int((y1 - y0) / CELL) + 1
    gx, gy = np.meshgrid(x0 + CELL * np.arange(nx), y1 - CELL * np.arange(ny))
    p = RC.terms((np.stack([gx.ravel(), gy.ravel()], 1) - mid) / sc) @ back
    im = Image.open(pic).convert("RGB"); im = im.reduce(max(1, round(4 * im.width / full))); k = im.width / full; a = np.asarray(im)
    rgb = [ndi.map_coordinates(a[..., c], [p[:, 1] * k, p[:, 0] * k], output=np.float32, order=1, mode="nearest").reshape(ny, nx) / 255 for c in range(3)]
    inside = ndi.binary_erosion(MP(ring).contains_points(np.stack([gx.ravel(), gy.ravel()], 1)).reshape(ny, nx), iterations=5)
    return rgb, inside, (x0, y1)

def inks(rgb, inside):
    r, g, b = rgb
    fine = lambda a: np.clip(a - ndi.gaussian_filter(a, ST["detail"]), 0, None)
    dark = np.where((b - (r + g) / 2 > .03) | (r - b > .15), 0, fine(1 - (r + g + b) / 3))
    red = fine(r - g)
    return {k: np.where(inside, v, 0).astype(np.float32) for k, v in (("dark", dark), ("red", red), ("both", np.maximum(dark, red)))}

class Sheet:
    def __init__(self, ann, pic, road):
        rgb, self.inside, self.origin = ground_rgb(ann, pic)
        self.ink = inks(rgb, self.inside); self.shape = self.inside.shape
        x0, y1 = self.origin; ny, nx = self.shape; self.near = {}
        for name, (lines, box) in road.items():
            k = np.where((box[:, 0] < x0 + nx * CELL + 45000) & (box[:, 2] > x0 - 45000) & (box[:, 1] < y1 + 45000) & (box[:, 3] > y1 - ny * CELL - 45000))[0]
            self.near[name] = ([lines[i] for i in k], box[k])
        self.cache = {}

    def answer(self, variant, move=(0, 0), half=None):
        ink, name = variant; ny, nx = self.shape; key = (name, tuple(move))
        if key not in self.cache:
            lines, box = self.near[name]; m = np.array(move, float)
            self.cache[key] = (ndi.gaussian_filter(RC.draw_lines([l - m for l in lines], box - np.tile(m, 2), self.origin, self.shape), ST["blur"])
                               if lines else np.zeros((ny + 2 * R, nx + 2 * R), np.float32))
        fine = self.ink[ink]
        if half is not None:
            yy, xx = np.indices(fine.shape); fine = np.where(((yy // 100) + (xx // 100)) % 2 == half, fine, 0).astype(np.float32)
        return RS.verdict(V2.windows(fine, self.inside, self.cache[key], 3, False, 1.0 if half is None else .5))

def selftest():
    """A sheet drawn from the OSM roads themselves, 600 m east and 300 m south of them, must read (600, -300)."""
    lines, box = roads()["main"]
    origin = tuple(RT.bonne(np.array([[106.0, 20.8]]))[0]); shape = (1200, 900)
    base = ndi.gaussian_filter(RC.draw_lines(lines, box, origin, shape), ST["blur"])
    moved = RC.draw_lines([l + (600, -300) for l in lines], box, origin, shape)[R:-R, R:-R]
    e = RS.verdict(V2.windows(moved, np.ones(shape, bool), base, 3, False))
    print("estimate", e); assert e is not None and np.abs(e - (600, -300)).max() <= CELL

def split():
    seen = json.loads((M.ROOT / "live-compare/live-on-clicks.json").read_text())
    held = {(r["name"], r["ed"]) for r in json.loads((RC.W / "score.json").read_text())["held"]}
    fresh = {r["sheet"] for r in json.loads((RC.W / "sweep-test.json").read_text())["rows"]}
    pics = RC.pictures(); seen = [r for r in seen if r["sheet"] in pics]
    return ([r for r in seen if r["sheet"] not in fresh and (r["name"], r["ed"]) not in held],
            [r for r in seen if r["sheet"] in fresh or (r["name"], r["ed"]) in held])

def score():
    out = RC.W / "road-score.json"; assert not out.exists(), "scored once"
    L = json.loads((M.ROOT / "live-compare/live.json").read_text()); road = roads(); pics = RC.pictures()
    tune, judge = split(); print("tune", len(tune), "judge", len(judge), flush=True)
    tally = collections.Counter(); answered = collections.Counter()
    for n, r in enumerate(tune, 1):
        s = Sheet(L[r["ed"]]["ann"][r["sheet"]], pics[r["sheet"]], road)
        for v in VARIANTS:
            answered[v] += s.answer(v) is not None
            a, b = s.answer(v, half=0), s.answer(v, half=1)
            tally[v] += a is not None and b is not None and np.hypot(*(a - b)) <= 150
        if n % 10 == 0: print("tune", n, flush=True)
    for v in VARIANTS: print("tune", v, "halves agree", tally[v], "answered", answered[v], flush=True)
    best = max(VARIANTS, key=lambda v: (tally[v], answered[v])); print("chosen", best, flush=True)
    V2_rows = json.loads((RC.W / "v2.json").read_text())["rows"]                      # river answers for the judge sheets
    river = {(r["name"], r["ed"]): r["base"]["est"] for r in V2_rows}
    pts = {}
    for folder in ("blind-561", "harm-test-325", "grid-test-325", "blind-mixed", "blind-print"):
        for sid, v in json.loads((M.ROOT / folder / "points.json").read_text())["sheets"].items():
            if len(v["pairs"]) >= 2: pts[sid] = v["pairs"]
    rng = np.random.default_rng(77); rows = []
    for n, r in enumerate(judge, 1):
        sid = r["sheet"]; ann = L[r["ed"]]["ann"][sid]; s = Sheet(ann, pics[sid], road)
        p = pts[sid]; pix = np.array([x["pixel"] for x in p], float); lat, lon = np.array([x["modern"] for x in p], float).T
        click = np.median(RT.bonne(B.warp(ann)(pix)) - RT.bonne(np.c_[lon, lat]), 0)
        a = rng.uniform(0, 2 * np.pi); move = tuple(1000 * np.array([np.cos(a), np.sin(a)])); side = (37500.0 * rng.choice((-1, 1)), 0.0)
        e = s.answer(best); m = None if e is None else s.answer(best, move=move); c = s.answer(best, move=side)
        w = river[(r["name"], r["ed"])]
        rows.append(dict(name=r["name"], ed=r["ed"], click_miss=r["live_miss_m"], road=None if e is None else [round(float(x)) for x in e], river=w,
                         recovered=None if e is None else bool(m is not None and np.hypot(*(m - e - move)) <= 150),
                         cell_near=bool(c is not None and np.hypot(*c) <= 600),
                         click_gap=None if e is None else round(float(np.hypot(*(e - click))))))
        if n % 20 == 0: print("judge", n, flush=True)
    ans = [r for r in rows if r["road"]]; both = [r for r in ans if r["river"]]; good = [r for r in ans if r["click_miss"] <= 300]
    rec = sum(r["recovered"] for r in ans); agree = sum(np.hypot(*np.subtract(r["road"], r["river"])) <= 150 for r in both)
    bad = sum(np.hypot(*r["road"]) > 600 for r in good); cell = sum(r["cell_near"] for r in rows)
    res = dict(chosen=list(best), judged=len(rows), answered=len(ans), recovered=int(rec), both=len(both), agree=int(agree), good=len(good), good_flagged=int(bad),
               cell_passed=int(cell), only_road=sum(bool(r["road"]) and not r["river"] for r in rows),
               median_gap_to_clicks=float(np.median([r["click_gap"] for r in ans])) if ans else None,
               marks=[bool(ans) and rec >= .8 * len(ans), None if len(both) < 25 else bool(agree >= .8 * len(both)), bool(good) and bad <= .1 * len(good), cell <= .05 * len(rows)])
    res["verdict"] = "pass" if all(x is True for x in res["marks"]) else "fail"
    out.write_text(json.dumps(dict(result=res, tune={"/".join(v): [tally[v], answered[v]] for v in VARIANTS}, rows=rows), indent=1, ensure_ascii=False, default=lambda x: x.item()))
    print(json.dumps(res, indent=1, default=lambda x: x.item()))

def sweep():
    res = json.loads((RC.W / "road-score.json").read_text())["result"]; assert res["verdict"] == "pass", "the test did not pass"
    best = tuple(res["chosen"]); L = json.loads((M.ROOT / "live-compare/live.json").read_text()); road = roads(); pics = RC.pictures()
    rows = json.loads((RC.W / "sweep.json").read_text()); out = []
    for n, r in enumerate(rows, 1):
        try: e = Sheet(L[r["ed"]]["ann"][r["sheet"]], pics[r["sheet"]], road).answer(best)
        except Exception as x: e = None
        w = np.array([r["east"], r["north"]], float) if "off" in r else None
        kind = "neither" if e is None and w is None else "one only" if e is None or w is None else "agree" if np.hypot(*(e - w)) <= 150 else "disagree"
        out.append(dict(sheet=r["sheet"], name=r["name"], ed=r["ed"], kind=kind, river=None if w is None else [round(float(x)) for x in w], road=None if e is None else [round(float(x)) for x in e]))
        if n % 100 == 0: print(n, "of", len(rows), flush=True)
    (RC.W / "road-sweep.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    for ed in ("1st", "2nd"): print(ed, dict(collections.Counter(r["kind"] for r in out if r["ed"] == ed)))
    for r in out:
        big = [np.hypot(*v) for v in (r["river"], r["road"]) if v]
        if big and max(big) > 600: print(f"  {r['name']:22} {r['ed']} {r['kind']:9} river {None if not r['river'] else round(float(np.hypot(*r['river'])))} road {None if not r['road'] else round(float(np.hypot(*r['road'])))}")

if __name__ == "__main__":
    {"osm": osm, "selftest": selftest, "score": score, "sweep": sweep}[sys.argv[1]]()
