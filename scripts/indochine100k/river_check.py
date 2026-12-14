"""OSM water against a sheet's blue lines (rule: docs/research/river-check.md). Local data only.
  PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/indochine100k/river_check.py osm | selftest | score
Run from the vma-indochine root."""
import glob, json, os, random, re, subprocess, sys
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from scipy.signal import fftconvolve
from matplotlib.path import Path as MP
from PIL import Image, ImageDraw
import blind_561 as B
import blind_mixed as M
from vma_place import route_325 as RT

Image.MAX_IMAGE_PIXELS = None
W = M.ROOT / "river-check"; PBF = Path.home() / "Work/Data/osm/vn/vietnam-latest.osm.pbf"
MAIN = Path.home() / "Work/Projects/vietnam-map-archive/work/indochine-100k"
CELL, R, SEED = 30.0, 67, "river"                      # grid cell m; search radius in cells (2 km)
SETTINGS = [dict(detail=d, blur=b, clear=c) for d in (2, 4) for b in (2, 4) for c in (1.1, 1.3, 1.6)]

def osm():
    W.mkdir(exist_ok=True); (W / ".gitignore").write_text("*\n!.gitignore\n")
    where = "waterway IN ('river','stream','canal') OR other_tags LIKE '%\"natural\"=>\"coastline\"%'"
    subprocess.run(["ogr2ogr", "-f", "GPKG", str(W / "water.gpkg"), str(PBF), "lines", "-where", where, "-overwrite"], check=True)

def water():
    """Every OSM water line as grid metres."""
    import pyogrio
    g = pyogrio.read_dataframe(W / "water.gpkg", columns=[])
    out = []
    for geom in g.geometry:
        xy = np.asarray(geom.coords)
        if len(xy) > 1: out.append(RT.bonne(xy[:, :2]))
    return out, np.array([[*l.min(0), *l.max(0)] for l in out])

def pictures():
    pics = {}
    for f in sorted(glob.glob(str(M.ROOT / "*/pictures/*.jpg")) + glob.glob(str(M.ROOT / "*/pics/*.jpg"))):
        if os.path.getsize(f): pics.setdefault(Path(f).name.split(".")[0], f)
    for f in sorted(glob.glob(str(MAIN / "terrain-561/*.png"))): pics.setdefault(Path(f).stem, f)
    return pics

def terms(p):
    x, y = p[:, 0], p[:, 1]
    return np.stack([np.ones_like(x), x, y, x * x, x * y, y * y, x ** 3, x * x * y, x * y * y, y ** 3], 1)

def on_ground(ann, pic):
    """The scan's blueness on the ground grid: (values, inside-frame mask, grid origin x0, y1)."""
    item = ann["items"][0]; warp = B.warp(ann)
    poly = np.array([p.split(",") for p in re.search(r'points="([^"]+)"', item["target"]["selector"]["value"]).group(1).split()], float)
    full = item["target"]["source"]["width"]
    lo, hi = poly.min(0), poly.max(0); u, v = np.meshgrid(np.linspace(lo[0], hi[0], 12), np.linspace(lo[1], hi[1], 12))
    px = np.stack([u.ravel(), v.ravel()], 1); xy = RT.bonne(warp(px)); mid, sc = xy.mean(0), 2e4
    back = np.linalg.lstsq(terms((xy - mid) / sc), px, rcond=None)[0]                       # ground -> pixel
    assert np.abs(terms((xy - mid) / sc) @ back - px).max() < 40, "inverse fit poor"
    ring = RT.bonne(warp(poly)); x0, y0 = ring.min(0); x1, y1 = ring.max(0)
    nx, ny = int((x1 - x0) / CELL) + 1, int((y1 - y0) / CELL) + 1
    gx, gy = np.meshgrid(x0 + CELL * np.arange(nx), y1 - CELL * np.arange(ny))
    p = terms((np.stack([gx.ravel(), gy.ravel()], 1) - mid) / sc) @ back
    im = Image.open(pic).convert("RGB"); im = im.reduce(max(1, round(4 * im.width / full))); k = im.width / full; a = np.asarray(im)
    r, g, b = [ndi.map_coordinates(a[..., c], [p[:, 1] * k, p[:, 0] * k], output=np.float32, order=1, mode="nearest").reshape(ny, nx) / 255 for c in range(3)]
    inside = ndi.binary_erosion(MP(ring).contains_points(np.stack([gx.ravel(), gy.ravel()], 1)).reshape(ny, nx), iterations=5)
    return b - (r + g) / 2, inside, (x0, y1)

def draw_lines(lines, box, origin, shape):
    """OSM lines on the sheet's grid with a margin of R cells all round."""
    x0, y1 = origin; ny, nx = shape
    lo = np.array([x0 - R * CELL, y1 - (ny + R) * CELL]); hi = np.array([x0 + (nx + R) * CELL, y1 + R * CELL])
    hit = np.where((box[:, 0] < hi[0]) & (box[:, 2] > lo[0]) & (box[:, 1] < hi[1]) & (box[:, 3] > lo[1]))[0]
    im = Image.new("L", (nx + 2 * R, ny + 2 * R), 0); d = ImageDraw.Draw(im)
    for i in hit:
        l = lines[i]
        d.line([(float((x - x0) / CELL + R), float((y1 - y) / CELL + R)) for x, y in l], fill=255, width=1)
    return np.asarray(im, np.float32) / 255

def windows(blue, inside, ref, st):
    """For each of 3 x 3 windows, the shift (east, north, metres) of the sheet against OSM, or None."""
    fine = blue - ndi.gaussian_filter(blue, st["detail"]); fine = np.where(inside, np.clip(fine, 0, None), 0).astype(np.float32)
    ref = ndi.gaussian_filter(ref, st["blur"])
    ny, nx = blue.shape; out = []
    for i in range(3):
        for j in range(3):
            ys, xs = slice(i * ny // 3, (i + 1) * ny // 3), slice(j * nx // 3, (j + 1) * nx // 3)
            a, m = fine[ys, xs], inside[ys, xs]
            sub = ref[ys.start:ys.stop + 2 * R, xs.start:xs.stop + 2 * R]
            if m.mean() < .5 or (a > .03).sum() < 300 or (sub > .02).sum() < 1500: out.append(None); continue
            a = np.where(m, a - a[m].mean(), 0).astype(np.float32)
            num = fftconvolve(sub, a[::-1, ::-1], mode="valid")
            one = np.ones_like(a)
            s1 = fftconvolve(sub, one, mode="valid"); s2 = fftconvolve(sub * sub, one, mode="valid")
            c = num / (np.sqrt(np.clip(s2 - s1 * s1 / a.size, 1e-6, None)) * np.sqrt((a * a).sum()) + 1e-9)
            py, px = np.unravel_index(c.argmax(), c.shape); yy, xx = np.mgrid[0:c.shape[0], 0:c.shape[1]]
            far = np.hypot(yy - py, xx - px) * CELL > 300
            if c[py, px] <= 0 or c[py, px] < st["clear"] * c[far].max(): out.append(None); continue
            # the window sits best at ref offset (px - R, py - R): OSM lies there, so the sheet is off by the opposite
            out.append(((R - px) * CELL, (py - R) * CELL))
    return out

def estimate(ws):
    got = [w for w in ws if w is not None]
    return None if len(got) < 2 else np.median(np.array(got, float), 0)

def selftest():
    """A sheet made from the OSM lines themselves, placed 600 m east and 300 m south of them, must read (600, -300)."""
    lines, box = water()
    origin = tuple(RT.bonne(np.array([[106.0, 20.8]]))[0]); shape = (1200, 900)             # the Red River delta: dense water
    base = draw_lines(lines, box, origin, shape)
    moved = draw_lines([l + (600, -300) for l in lines], box, origin, shape)[R:-R, R:-R]
    ws = windows(moved, np.ones(shape, bool), base, dict(detail=2, blur=2, clear=1.1))
    e = estimate(ws); print("windows answering", sum(w is not None for w in ws), "estimate", e)
    assert e is not None and np.abs(e - (600, -300)).max() <= CELL

def overlay(*names):
    """Pictures for a person: the sheet on the ground at its live placement, today's water in red, and each blind click:
    blue dot = where the live placement puts the point clicked on the sheet, black cross = where it is today."""
    L = json.loads((M.ROOT / "live-compare/live.json").read_text()); seen = json.loads((M.ROOT / "live-compare/live-on-clicks.json").read_text())
    pts = {}
    for folder in ("blind-561", "harm-test-325", "grid-test-325", "blind-mixed", "blind-print"):
        for sid, v in json.loads((M.ROOT / folder / "points.json").read_text())["sheets"].items():
            if len(v["pairs"]) >= 2: pts[sid] = v["pairs"]
    pics = pictures(); lines, box = water(); (W / "overlays").mkdir(exist_ok=True)
    for r in seen:
        if r["name"] not in names: continue
        sid = r["sheet"]; ann = L[r["ed"]]["ann"][sid]
        item = ann["items"][0]; warp = B.warp(ann)
        _, inside, (x0, y1) = on_ground(ann, pics[sid]); ny, nx = inside.shape
        gx, gy = np.meshgrid(x0 + CELL * np.arange(nx), y1 - CELL * np.arange(ny))
        full = item["target"]["source"]["width"]; im = Image.open(pics[sid]).convert("RGB"); k = im.width / full; a = np.asarray(im)
        poly = np.array([p.split(",") for p in re.search(r'points="([^"]+)"', item["target"]["selector"]["value"]).group(1).split()], float)
        lo, hi = poly.min(0), poly.max(0); u, v = np.meshgrid(np.linspace(lo[0], hi[0], 12), np.linspace(lo[1], hi[1], 12))
        px = np.stack([u.ravel(), v.ravel()], 1); xy = RT.bonne(warp(px)); mid, sc = xy.mean(0), 2e4
        back = np.linalg.lstsq(terms((xy - mid) / sc), px, rcond=None)[0]
        q = terms((np.stack([gx.ravel(), gy.ravel()], 1) - mid) / sc) @ back
        rgb = np.stack([ndi.map_coordinates(a[..., c], [q[:, 1] * k, q[:, 0] * k], order=1, mode="constant", cval=255).reshape(ny, nx) for c in range(3)], 2)
        ref = draw_lines(lines, box, (x0, y1), (ny, nx))[R:-R, R:-R] > 0
        rgb[ref] = (0.35 * rgb[ref] + 0.65 * np.array([220, 0, 0])).astype(rgb.dtype)
        out = Image.fromarray(rgb.astype(np.uint8)); d = ImageDraw.Draw(out)
        at = lambda p: (float((p[0] - x0) / CELL), float((y1 - p[1]) / CELL))
        for n, p in enumerate(pts[sid], 1):
            ours = at(RT.bonne(warp(np.array([p["pixel"]], float)))[0]); now = at(RT.bonne(np.array([[p["modern"][1], p["modern"][0]]]))[0])
            d.line([ours, now], fill=(0, 0, 0), width=3)
            d.ellipse([ours[0] - 9, ours[1] - 9, ours[0] + 9, ours[1] + 9], outline=(0, 60, 255), width=5)
            d.line([now[0] - 10, now[1] - 10, now[0] + 10, now[1] + 10], fill=(0, 0, 0), width=5); d.line([now[0] - 10, now[1] + 10, now[0] + 10, now[1] - 10], fill=(0, 0, 0), width=5)
            d.text((ours[0] + 12, ours[1] - 6), str(n), fill=(0, 0, 0))
        slug = re.sub(r"[^A-Za-z0-9]+", "-", r["name"]).strip("-")
        out.save(W / "overlays" / f"{slug}.jpg", quality=85); print(W / "overlays" / f"{slug}.jpg", out.size)

def score():
    out = W / "score.json"; assert not out.exists(), "scored once"
    L = json.loads((M.ROOT / "live-compare/live.json").read_text())
    seen = json.loads((M.ROOT / "live-compare/live-on-clicks.json").read_text())
    from shapely.geometry import shape, Point
    from shapely.ops import unary_union
    from shapely.prepared import prep
    F = json.loads((Path.home() / "Work/Data/osm/vn/vietnam-latest.admin.geojson").read_text())["features"]
    vn = prep(unary_union([shape(f["geometry"]).buffer(0) for f in F if str(f["properties"].get("admin_level")) == "4" and f["geometry"]["type"] in ("Polygon", "MultiPolygon")]))
    pts = {}
    for folder in ("blind-561", "harm-test-325", "grid-test-325", "blind-mixed", "blind-print"):
        for sid, v in json.loads((M.ROOT / folder / "points.json").read_text())["sheets"].items():
            if len(v["pairs"]) >= 2: pts[sid] = v["pairs"]
    pics = pictures(); S = []
    for r in seen:
        sid = r["sheet"]; ann = L[r["ed"]]["ann"][sid]
        px = np.array([f["properties"]["resourceCoords"] for f in ann["items"][0]["body"]["features"]], float)
        lo, hi = px.min(0), px.max(0); g = np.array([[x, y] for x in np.linspace(lo[0], hi[0], 6) for y in np.linspace(lo[1], hi[1], 6)])
        if np.mean([vn.contains(Point(a, b)) for a, b in B.warp(ann)(g)]) < .8 or sid not in pics: continue
        p = pts[sid]; pix = np.array([x["pixel"] for x in p], float); lat, lon = np.array([x["modern"] for x in p], float).T
        v = np.median(RT.bonne(B.warp(ann)(pix)) - RT.bonne(np.c_[lon, lat]), 0)
        S.append(dict(sheet=sid, name=r["name"], ed=r["ed"], ann=ann, pic=pics[sid], truth=v, miss=r["live_miss_m"]))
    S.sort(key=lambda s: s["sheet"]); random.Random(SEED).shuffle(S)
    half = len(S) // 2; tune, held = S[:half], S[half:]
    print("sheets", len(S), "tune", len(tune), "held", len(held), flush=True)
    lines, box = water()
    def run(sheets, settings):
        res = [[] for _ in settings]
        for s in sheets:
            blue, inside, origin = on_ground(s["ann"], s["pic"]); ref = draw_lines(lines, box, origin, blue.shape)
            for k, st in enumerate(settings):
                e = estimate(windows(blue, inside, ref, st))
                res[k].append(dict(name=s["name"], ed=s["ed"], miss=s["miss"], truth=[round(float(x)) for x in s["truth"]],
                                   est=None if e is None else [round(float(x)) for x in e]))
        return res
    near = lambda r: r["est"] is not None and np.hypot(*np.subtract(r["est"], r["truth"])) <= 300
    T = run(tune, SETTINGS)
    table = [(sum(map(near, rows)), sum(r["est"] is not None for r in rows), st) for st, rows in zip(SETTINGS, T)]
    for t in table: print("tune", t[2], "within 300 m", t[0], "answered", t[1], flush=True)
    ok = [t for t in table if t[1] >= len(tune) / 2] or table
    st = max(ok, key=lambda t: (t[0], t[0] / max(t[1], 1)))[2]
    H = run(held, [st])[0]
    ans = [r for r in H if r["est"] is not None]; good = [r for r in ans if r["miss"] <= 300]
    rng = np.random.default_rng(561)
    planted = sum(np.hypot(*(np.array(r["est"]) + 1000 * np.array([np.cos(a), np.sin(a)]))) > 600 for r, a in zip(ans, rng.uniform(0, 2 * np.pi, len(ans))))
    m = dict(settings=st, held=len(H), answered=len(ans), within_300=sum(map(near, ans)), good=len(good), good_flagged=sum(np.hypot(*r["est"]) > 600 for r in good),
             planted_flagged=int(planted), bad_sheets=[dict(name=r["name"], miss=r["miss"], est=r["est"]) for r in H if r["miss"] > 600])
    m["marks"] = [len(ans) >= .5 * len(H), bool(ans) and m["within_300"] >= .7 * len(ans), bool(good) and m["good_flagged"] <= .1 * len(good), bool(ans) and planted >= .8 * len(ans)]
    m["verdict"] = "pass" if all(m["marks"]) else "kill"
    out.write_text(json.dumps(dict(result=m, tune=[dict(within_300=a, answered=b, settings=c) for a, b, c in table], held=H), indent=1, ensure_ascii=False, default=lambda x: x.item()))
    print(json.dumps(m, indent=1, ensure_ascii=False, default=lambda x: x.item()))

if __name__ == "__main__":
    {"osm": osm, "selftest": selftest, "score": score, "overlay": overlay}[sys.argv[1]](*sys.argv[2:])
