"""The river check on live sheets (rule: docs/research/river-check.md, "Sweep test"). Frozen matcher from river_check.
  PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/indochine100k/river_sweep.py test
  ... VMA_TILES_R2=1 ... fetch     (quarter-size scans, tiles host only)
  ... sweep                        (every live public sheet)
Run from the vma-indochine root."""
import json, os, sys
from pathlib import Path
import numpy as np
import river_check as RC

M, B, RT = RC.M, RC.B, RC.RT
ST = dict(detail=2, blur=4, clear=1.1)                     # frozen on the Vietnam tune half
NEAR, FAR = 300, 600

def verdict(ws):
    """(east, north) of the whole sheet, or None: too few windows answer, or they disagree."""
    got = np.array([w for w in ws if w is not None], float)
    if len(got) < 2: return None
    mid = np.median(got, 0)
    return mid if (np.hypot(*(got - mid).T) <= NEAR).sum() * 3 >= len(got) * 2 else None

def load():
    L = json.loads((M.ROOT / "live-compare/live.json").read_text())
    lines = []
    for f in sorted(RC.W.glob("water*.gpkg")):
        import pyogrio
        for geom in pyogrio.read_dataframe(f, columns=[]).geometry:
            xy = np.asarray(geom.coords)
            if len(xy) > 1: lines.append(RT.bonne(xy[:, :2]))
    return L, lines, np.array([[*l.min(0), *l.max(0)] for l in lines]), RC.pictures()

def draw_moved(ann, pic, lines, box, moves):
    """The check's answer for this sheet with the water moved by each of `moves` metres (the answer then grows by the move)."""
    blue, inside, origin = RC.on_ground(ann, pic)
    x0, y1 = origin; ny, nx = blue.shape; pad = 45000
    near = np.where((box[:, 0] < x0 + nx * RC.CELL + pad) & (box[:, 2] > x0 - pad) & (box[:, 1] < y1 + pad) & (box[:, 3] > y1 - ny * RC.CELL - pad))[0]
    sub, sbox = [lines[i] for i in near], box[near]
    out = []
    for move in moves:
        move = np.array(move, float)
        ref = RC.draw_lines([l - move for l in sub], sbox - np.tile(move, 2), origin, blue.shape) if len(sub) else np.zeros((ny + 2 * RC.R, nx + 2 * RC.R), np.float32)
        out.append(verdict(RC.windows(blue, inside, ref, ST)))
    return out

def test():
    out = RC.W / "sweep-test.json"; assert not out.exists(), "scored once"
    seen = json.loads((M.ROOT / "live-compare/live-on-clicks.json").read_text())
    from shapely.geometry import shape, Point
    from shapely.ops import unary_union
    from shapely.prepared import prep
    F = json.loads((Path.home() / "Work/Data/osm/vn/vietnam-latest.admin.geojson").read_text())["features"]
    vn = prep(unary_union([shape(f["geometry"]).buffer(0) for f in F if str(f["properties"].get("admin_level")) == "4" and f["geometry"]["type"] in ("Polygon", "MultiPolygon")]))
    L, lines, box, pics = load(); rng = np.random.default_rng(600); rows = []
    for r in seen:
        sid = r["sheet"]; ann = L[r["ed"]]["ann"][sid]
        if sid not in pics: continue
        px = np.array([f["properties"]["resourceCoords"] for f in ann["items"][0]["body"]["features"]], float)
        lo, hi = px.min(0), px.max(0); g = np.array([[x, y] for x in np.linspace(lo[0], hi[0], 6) for y in np.linspace(lo[1], hi[1], 6)])
        if np.mean([vn.contains(Point(a, b)) for a, b in B.warp(ann)(g)]) >= .8: continue
        a = rng.uniform(0, 2 * np.pi); move = 1000 * np.array([np.cos(a), np.sin(a)]); side = (37500.0 * rng.choice((-1, 1)), 0)
        e, m, c = draw_moved(ann, pics[sid], lines, box, [(0, 0), move, side])
        rows.append(dict(sheet=sid, name=r["name"], ed=r["ed"], click_miss=r["live_miss_m"], move=[round(float(x)) for x in move],
                         est=None if e is None else [round(float(x)) for x in e], moved=None if m is None else [round(float(x)) for x in m],
                         cell=None if c is None else [round(float(x)) for x in c]))
        print(len(rows), r["name"], rows[-1]["est"], rows[-1]["moved"], rows[-1]["cell"], flush=True)
    ans = [r for r in rows if r["est"]]; n = len(ans); good = [r for r in ans if r["click_miss"] <= NEAR]
    m2 = sum(bool(r["moved"]) and np.hypot(*r["moved"]) > FAR for r in ans)
    m3 = sum(bool(r["moved"]) and np.hypot(*(np.subtract(r["moved"], r["est"]) - r["move"])) <= 150 for r in ans)
    m4 = sum(bool(r["cell"]) and np.hypot(*r["cell"]) <= FAR for r in rows)
    m5 = sum(np.hypot(*r["est"]) > FAR for r in good)
    res = dict(held=len(rows), answered=n, moved_flagged=m2, moved_measured=m3, one_cell_passed_as_near=m4, good=len(good), good_flagged=m5,
               marks=[n >= .5 * len(rows), n > 0 and m2 >= .8 * n, n > 0 and m3 >= .8 * n, m4 <= .05 * len(rows), bool(good) and m5 <= .1 * len(good)],
               reported=dict(over_600=[dict(name=r["name"], est=r["est"], click=r["click_miss"]) for r in ans if np.hypot(*r["est"]) > FAR],
                             clicked_bad=[dict(name=r["name"], click=r["click_miss"], est=r["est"]) for r in rows if r["click_miss"] > FAR]))
    res["verdict"] = "pass" if all(res["marks"]) else "kill"
    out.write_text(json.dumps(dict(result=res, rows=rows), indent=1, ensure_ascii=False, default=lambda x: x.item()))
    print(json.dumps(res, indent=1, ensure_ascii=False, default=lambda x: x.item()))

def wanted():
    L = json.loads((M.ROOT / "live-compare/live.json").read_text())
    return [(ed, r) for ed in ("1st", "2nd") for r in L[ed]["rows"] if r["status"] == "public"], L

def fetch():
    assert os.environ.get("VMA_TILES_R2") == "1", "set VMA_TILES_R2=1: pictures come from the tiles host only"
    import socket, requests
    _g = socket.getaddrinfo
    def _v4(*a, **k):                                      # IPv6 to the tile host hangs (13 Dec): IPv4 only
        k["family"] = socket.AF_INET
        if len(a) > 2: a = a[:2] + a[3:]
        return _g(*a, **k)
    socket.getaddrinfo = _v4
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "work/core"))
    from vma_core import iiif as T
    real, count, own = requests.get, [0], T._vma_get
    def only_tiles(url, *a, **k):
        assert url.startswith("https://tiles.maparchive.vn/"), f"refused: {url}"
        count[0] += 1; return real(url, *a, **k)
    def only_tiles_session(url, *a, **k):
        assert url.startswith("https://tiles.maparchive.vn/"), f"refused: {url}"
        return own(url, *a, **k)
    requests.get, T._vma_get = only_tiles, only_tiles_session
    rows, L = wanted(); have = RC.pictures(); pics = RC.W / "pictures"; pics.mkdir(exist_ok=True)
    todo = [(ed, r) for ed, r in rows if r["id"] not in have]; failed = []
    print("to fetch", len(todo), flush=True)
    for n, (ed, r) in enumerate(todo, 1):
        sid = r["id"]
        try:
            base = B.sheet_base(sid); info = T.get_image_info(base); W0, H0 = info["width"], info["height"]
            assert W0 == L[ed]["ann"][sid]["items"][0]["target"]["source"]["width"], "size differs from the annotation"
            stats = {}; im = T.fetch_crop_level0(base, 0, 0, W0, H0, W0 // 4, stats=stats, max_workers=6)
            assert stats.get("coverage") == 1.0, ("tiles missing", stats)          # never keep a picture with a hole
            im.convert("RGB").save(pics / f"{sid}.jpg", quality=88)
        except Exception as e: failed.append((r["name"], repr(e)[:120]))
        print(f"{n}/{len(todo)} | requests to the tiles host so far: {count[0]}", flush=True)
    print("failed", failed)

def sweep():
    rows, L = wanted(); _, lines, box, pics = load(); out = []
    for n, (ed, r) in enumerate(rows, 1):
        sid = r["id"]; rec = dict(sheet=sid, name=r["name"], ed=ed)
        if sid not in pics: out.append(dict(rec, why="no scan")); continue
        try: e, = draw_moved(L[ed]["ann"][sid], pics[sid], lines, box, [(0, 0)])
        except Exception as x: out.append(dict(rec, why=repr(x)[:120])); continue
        if e is None: out.append(dict(rec, why="too little water, or windows disagree"))
        else: out.append(dict(rec, east=round(float(e[0])), north=round(float(e[1])), off=round(float(np.hypot(*e)))))
        if n % 50 == 0: print(n, "of", len(rows), flush=True)
    (RC.W / "sweep.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    for ed in ("1st", "2nd"):
        x = [r for r in out if r["ed"] == ed]; a = [r["off"] for r in x if "off" in r]
        print(ed, "sheets", len(x), "answered", len(a), "within 300", sum(v <= NEAR for v in a), "300-600", sum(NEAR < v <= FAR for v in a), "over 600", sum(v > FAR for v in a))
    for r in sorted((r for r in out if r.get("off", 0) > FAR), key=lambda r: -r["off"]): print(f"   {r['off']:6} m  east {r['east']:6} north {r['north']:6}  {r['name']} ({r['ed']})")

def look():
    """For each sheet over 600 m: an 8 km square where its windows agree, today's water in red, left as placed now,
    right moved by the check's answer. Also prints the nine windows and the printed source."""
    from scipy import ndimage as ndi
    from PIL import Image, ImageDraw
    res = json.loads((RC.W / "sweep.json").read_text()); L, lines, box, pics = load()
    cards = json.loads((M.ROOT / "scout-cards-561.json").read_text()); (RC.W / "look").mkdir(exist_ok=True)
    for r in sorted((r for r in res if r.get("off", 0) > FAR), key=lambda r: -r["off"]):
        sid = r["sheet"]; ann = L[r["ed"]]["ann"][sid]; e = np.array([r["east"], r["north"]], float)
        blue, inside, (x0, y1) = RC.on_ground(ann, pics[sid]); ny, nx = blue.shape
        ws = RC.windows(blue, inside, RC.draw_lines(lines, box, (x0, y1), blue.shape), ST)
        fine = np.where(inside, np.clip(blue - ndi.gaussian_filter(blue, ST["detail"]), 0, None), 0)
        # the 8 km square, inside a window that agrees, where the sheet's blue lies most on the moved water
        moved = RC.draw_lines([l + e for l in lines], box, (x0, y1), blue.shape)[RC.R:-RC.R, RC.R:-RC.R]
        hit = ndi.uniform_filter(((fine > .03) & (ndi.maximum_filter(moved, 5) > 0)).astype(np.float32), int(8000 / RC.CELL))
        ok = np.zeros(blue.shape, bool)
        for k, w in enumerate(ws):
            if w is not None and np.hypot(*(np.array(w) - e)) <= NEAR: ok[(k // 3) * ny // 3:(k // 3 + 1) * ny // 3, (k % 3) * nx // 3:(k % 3 + 1) * nx // 3] = True
        cy, cx = np.unravel_index(np.where(ok, hit, -1).argmax(), blue.shape); h = int(4000 / RC.CELL)
        # the scan on the ground, in colour, for this square
        item = ann["items"][0]; warp = B.warp(ann); full = item["target"]["source"]["width"]
        im = Image.open(pics[sid]).convert("RGB"); s = im.width / full; a = np.asarray(im)
        gx, gy = np.meshgrid(x0 + RC.CELL * np.arange(cx - h, cx + h, 1 / 3), y1 - RC.CELL * np.arange(cy - h, cy + h, 1 / 3))
        u, v = np.meshgrid(np.linspace(0, full, 12), np.linspace(0, item["target"]["source"]["height"], 12))
        px = np.stack([u.ravel(), v.ravel()], 1); xy = RT.bonne(warp(px)); mid, sc = xy.mean(0), 2e4
        back = np.linalg.lstsq(RC.terms((xy - mid) / sc), px, rcond=None)[0]
        q = RC.terms((np.stack([gx.ravel(), gy.ravel()], 1) - mid) / sc) @ back
        rgb = np.stack([ndi.map_coordinates(a[..., c], [q[:, 1] * s, q[:, 0] * s], order=1, mode="constant", cval=255).reshape(gx.shape) for c in range(3)], 2).astype(np.uint8)
        panels = []
        for move in (np.zeros(2), e):
            out = Image.fromarray(rgb); d = ImageDraw.Draw(out)
            near = np.where((box[:, 0] < gx.max() + 4000) & (box[:, 2] > gx.min() - 4000) & (box[:, 1] < gy.max() + 4000) & (box[:, 3] > gy.min() - 4000))[0]
            for i in near:
                l = lines[i] + move
                d.line([(float((x - gx[0, 0]) / RC.CELL * 3), float((gy[0, 0] - y) / RC.CELL * 3)) for x, y in l], fill=(220, 0, 0), width=2)
            panels.append(out)
        w, hh = panels[0].size; both = Image.new("RGB", (w * 2 + 30, hh), (0, 0, 0)); both.paste(panels[0], (0, 0)); both.paste(panels[1], (w + 30, 0))
        slug = "".join(c if c.isascii() and c.isalnum() else "-" for c in r["name"]).strip("-")
        both.save(RC.W / "look" / f"{slug}.jpg", quality=88)
        print(f"{r['name']:20} {r['off']:5} m | windows {[None if w is None else (int(round(w[0], -1)), int(round(w[1], -1))) for w in ws]} | source {cards.get(r['name'], {}).get('survey_kinds')} | {RC.W / 'look' / (slug + '.jpg')}")

if __name__ == "__main__":
    {"test": test, "fetch": fetch, "sweep": sweep, "look": look}[sys.argv[1]]()
