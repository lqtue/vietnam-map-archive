#!/usr/bin/env python3
"""Copy of blind_561.py for the 1st-edition harm test (harm_test_325.py), plus the kind of feature clicked (13 Dec, Tuê). Original:
Blind test of the published second-edition placement. Rule: docs/research/blind-test-561.md.
Run from the main checkout root:  python3 <wt>/scripts/indochine100k/blind_561.py <command>
draw         the 30 sheets and the reserve order -> work/indochine-100k/blind-561/draw.json. Made once; downloads nothing.
check-score  the scoring code on the earlier hand points: the published 223 m, and the misses recorded at the click.
fetch        half-size pictures of the drawn sheets (VMA_TILES_R2=1; tiles host only). Never commit them.
serve        the click page on http://127.0.0.1:8803/
score        the verdict, from points.json."""
import glob, hashlib, json, math, os, random, sys, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import numpy as np
from scipy.interpolate import RBFInterpolator

HERE = Path(__file__).resolve()
W = HERE.parents[2] / "work/indochine-100k"
M = Path("work/indochine-100k")
OUT = W / "blind-561"
TRIAL = W / "grid-trial-561-hand.4f8a9adeaf0d.json"
SEED, N = 561, 30
LAOS = ["Attopeu (W)", "Attopeu (E)", "Haute-Sé Kong (W)", "Haute Sé Kong (E)", "Ban Phone (E)"]      # as serve_trial_561


def clicked():
    """Sheets that already hold a ground click in any points file."""
    seen = set()
    for f in glob.glob(str(W / "hand-points-561*.json")) + glob.glob(str(M / "*points*.json")):
        j = json.loads(Path(f).read_text())
        if isinstance(j, dict):
            seen |= {k for k, v in j.items() if isinstance(v, dict) and v.get("pairs")}
    return seen


def draw():
    out = OUT / "draw.json"
    if out.exists():
        sys.exit(f"{out} exists; the draw is made once")
    sha = hashlib.sha256(TRIAL.read_bytes()).hexdigest()[:12]
    assert sha == "4f8a9adeaf0d", sha
    sheets = {t["sheet"]: t["name"] for t in json.loads(TRIAL.read_text())["sheets"]}
    used = clicked()
    eligible = sorted(set(sheets) - used)
    assert (len(sheets), len(eligible)) == (348, 310), (len(sheets), len(eligible))
    order = random.Random(SEED).sample(eligible, len(eligible))
    OUT.mkdir(exist_ok=True)
    out.write_text(json.dumps({"seed": SEED, "trial_sha": sha, "eligible": len(eligible), "excluded_clicked": sorted(used & set(sheets)),
                               "sheets": [{"sheet": s, "name": sheets[s]} for s in order[:N]], "reserve": order[N:]}, indent=1))
    for i, s in enumerate(order[:N]):
        print(f"{i + 1:2d} {sheets[s]}")


BEFORE = Path("/Users/airm1/Work/Projects/vma-snapshots/261205-561-live-before-publish.json")
PICS, POINTS = OUT / "pics", OUT / "points.json"
PORT, REPEATS, PER_SHEET, SPARE = 8803, 8, 3, 5
R_M = 6378137.0


def merc(lon, lat):
    return np.c_[R_M * np.radians(lon), R_M * np.log(np.tan(np.pi / 4 + np.radians(lat) / 2))]


def unmerc(xy):
    return np.c_[np.degrees(xy[:, 0] / R_M), np.degrees(2 * np.arctan(np.exp(xy[:, 1] / R_M)) - np.pi / 2)]


def warp(ann):
    """scan pixel -> lon, lat, as the annotation asks (fitted in web mercator)."""
    body = ann.get("items", [ann])[0]["body"]
    px = np.array([f["properties"]["resourceCoords"] for f in body["features"]], float)
    ll = np.array([f["geometry"]["coordinates"] for f in body["features"]], float)
    geo, t = merc(ll[:, 0], ll[:, 1]), body.get("transformation") or {}
    if t.get("type") == "thinPlateSpline":
        f = RBFInterpolator(px, geo, kernel="thin_plate_spline", degree=1)
    else:
        assert t.get("type") == "polynomial" and t["options"]["order"] == 1, t
        A = np.linalg.lstsq(np.c_[px, np.ones(len(px))], geo, rcond=None)[0]
        f = lambda q: np.c_[q, np.ones(len(q))] @ A
    return lambda q: unmerc(f(np.asarray(q, float).reshape(-1, 2)))


def published(sid):
    return json.loads((W / "publish-561/ready" / f"{sid}.json").read_text())


def old():
    return {s: r["annotation"] for s, r in json.loads(BEFORE.read_text())["sheets"].items() if r["annotation"]}


def metres(ll, lat, lon):
    """ground distance from predicted (lon, lat) rows to clicked lat, lon."""
    return np.hypot((ll[:, 0] - lon) * 111320 * np.cos(np.radians(lat)), (ll[:, 1] - lat) * 110574)


def misses(sid, pairs, before):
    px = [p["pixel"] for p in pairs]
    lat, lon = np.array([p["modern"] for p in pairs], float).T
    new = metres(warp(published(sid))(px), lat, lon)
    was = metres(warp(before[sid])(px), lat, lon) if sid in before else None
    return new, was


def sheet_names():
    return {t["sheet"]: t["name"] for t in json.loads(TRIAL.read_text())["sheets"]}


def sheet_sizes():
    return json.loads((W / "publish-561-sizes.json").read_text())


def sheet_base(sid):
    return f"https://iiif.maparchive.vn/iiif/{sid}"       # the tiles route reads this id from R2


def check_score():
    sys.path.insert(0, str(HERE.parent))
    seen, hand = set(), {}
    for f, keep in (("hand-points-561-2026-12-04-spread.json", lambda p: p.get("view") == "live"),
                    ("hand-points-561-2026-12-04.json", lambda p: p.get("view") == "live"),
                    ("hand-points-561-2026-12-05-round2.json", lambda p: p.get("round") == 2)):   # as grid_trial_561.hand_points
        for sid, v in json.loads((W / f).read_text()).items():
            for p in v["pairs"]:
                k = (sid, tuple(p.get("pixel", ())))
                if "pixel" in p and keep(p) and k not in seen:
                    seen.add(k)
                    hand.setdefault(sid, []).append(p)
    before, new, was, recorded, now29, closer = old(), [], [], [], [], 0
    for sid, pairs in hand.items():
        a, b = misses(sid, pairs, before)
        new += list(a)
        if b is not None:                 # six of these sheets were drafts with no placement on the site
            was += list(b)
            now29 += list(a)
            closer += int(np.median(a) < np.median(b))
            recorded += [math.hypot(p["east_m"], p["north_m"]) for p in pairs]
    med = lambda x: round(float(np.median(x)))
    gap = np.abs(np.array(was) - np.array(recorded))
    print(f"sheets {len(hand)}, points {len(new)}: published median {med(new)} m")
    print(f"sheets already on the site, {len(was)} points: before {med(was)} m from the backup file, {med(recorded)} m as recorded at the click; "
          f"largest difference at a point {gap.max():.0f} m")
    print(f"same {len(was)} points, published: {med(now29)} m; sheets closer than before: {closer} of {len(hand) - 6}")
    assert (len(hand), len(new)) == (35, 126) and abs(med(new) - 223) <= 3, "published figure not given back"
    assert gap.max() <= 10, "the old placement is not the one that was clicked against"
    print("scoring code agrees with the earlier figures")


def fetch():
    assert os.environ.get("VMA_TILES_R2") == "1", "set VMA_TILES_R2=1: pictures come from the tiles host only"
    import requests
    from PIL import Image
    sys.path.insert(0, str(HERE.parents[2] / "work/core"))
    from vma_core import iiif as T
    real, count = requests.get, [0]

    def only_tiles(url, *a, **k):
        assert url.startswith("https://tiles.maparchive.vn/"), f"refused: {url}"
        count[0] += 1
        return real(url, *a, **k)

    requests.get = only_tiles
    get = T._vma_get

    def only_tiles_session(url, *a, **k):             # goes on to requests.get, which counts
        assert url.startswith("https://tiles.maparchive.vn/"), f"refused: {url}"
        return get(url, *a, **k)

    T._vma_get = only_tiles_session
    PICS.mkdir(parents=True, exist_ok=True)
    spare = json.loads((OUT / "draw.json").read_text())["reserve"][:SPARE]
    for n, sid in enumerate(queue() + spare, 1):
        out = PICS / f"{sid}.jpg"
        if out.exists():
            continue
        have = M / "approve-cache" / f"{sid}.sharp.jpg"
        full = sheet_sizes()[sid]
        if have.exists() and abs(Image.open(have).width - full[0] / 2) <= 2:
            out.write_bytes(have.read_bytes())
        else:
            base = sheet_base(sid)
            info = T.get_image_info(base)
            assert [info["width"], info["height"]] == full, (sid, info["width"], full)
            stats = {}
            im = T.fetch_crop_level0(base, 0, 0, full[0], full[1], full[0] // 2, stats=stats, max_workers=6)
            assert stats.get("coverage") == 1.0, (sid, "tiles missing", stats)       # never keep a picture with a hole
            im.convert("RGB").save(out, quality=88)
        got = Image.open(out).size
        assert abs(got[0] - full[0] / 2) <= 2 and abs(got[1] - full[1] / 2) <= 2, (sid, got, full)
        print(f"{n} | requests to the tiles host so far: {count[0]}", flush=True)


def queue(points=None):
    """The 30 drawn sheets, plus one reserve for each sheet left with fewer than 2 points."""
    d = json.loads((OUT / "draw.json").read_text())
    q = [r["sheet"] for r in d["sheets"]]
    if points:
        left = sum(1 for v in points["sheets"].values() if v.get("done") and len(v["pairs"]) < 2)
        q += d["reserve"][:left]
    return q


def quarters(sid):
    """This sheet's order of the four quarters (first three used, fourth spare), each with spots to look at, in picture pixels."""
    from PIL import Image
    im = np.asarray(Image.open(PICS / f"{sid}.jpg").convert("RGB"), float)
    full = sheet_sizes()[sid]
    k = im.shape[1] / full[0]
    body = published(sid)
    sel = body.get("items", [body])[0]["target"]["selector"]["value"]        # the printed frame, scan pixels
    pts = np.array([[float(v) for v in xy.split(",")] for xy in sel.split('points="')[1].split('"')[0].split()]) * k
    assert len(pts) == 4
    s, d = pts.sum(1), pts[:, 0] - pts[:, 1]
    nw, se, ne, sw = pts[s.argmin()], pts[s.argmax()], pts[d.argmax()], pts[d.argmin()]
    at = lambda u, v: (nw * (1 - u) + ne * u) * (1 - v) + (sw * (1 - u) + se * u) * v
    chroma = (im.max(2) - im.min(2)) > 40
    mark = chroma if chroma.mean() > 0.005 else im.sum(2) < 330
    order = random.Random(f"{SEED}:{sid}").sample(range(4), 4)
    out = []
    for q in order:
        u0, v0 = (q % 2) / 2, (q // 2) / 2
        cells = []
        for j in range(3):
            for i in range(3):
                c = at(u0 + (i + .5) / 6, v0 + (j + .5) / 6)
                r = int(min(abs(ne[0] - nw[0]), abs(sw[1] - nw[1])) / 14)
                x, y = int(c[0]), int(c[1])
                win = mark[max(0, y - r):y + r, max(0, x - r):x + r]
                edge = (i == 0 if q % 2 == 0 else i == 2) or (j == 0 if q // 2 == 0 else j == 2)
                cells.append((float(win.mean()) * (.7 if edge else 1), [float(c[0]), float(c[1])]))
        box = [[float(v) for v in at(u0 + a, v0 + b)] for a, b in ((0, 0), (.5, 0), (.5, .5), (0, .5))]
        out.append({"quarter": ["top left", "top right", "bottom left", "bottom right"][q], "box": box,
                    "spots": [c for _, c in sorted(cells, key=lambda t: -t[0])]})
    return out


def view_for(sid, quarter_or_spot, k, key, P):
    """How TODAY follows the old sheet around one place: a straight-line fit of the placement there (picture pixel ->
    lat, lon), moved 0.8-2.0 km in a random direction. A new shift every time a point is shown; all kept. The page never
    gets the unmoved fit."""
    pts = np.asarray(quarter_or_spot, float)
    lo, hi = pts.min(0), pts.max(0)
    gx, gy = np.meshgrid(np.linspace(lo[0], hi[0], 5), np.linspace(lo[1], hi[1], 5))
    grid = np.c_[gx.ravel(), gy.ravel()]
    ll = warp(published(sid))(grid / k)
    r = random.SystemRandom()
    d, a = r.uniform(800, 2000), r.uniform(0, 2 * math.pi)
    e, n = round(d * math.sin(a)), round(d * math.cos(a))
    P["shifts"].append([key, e, n])
    lat = ll[:, 1] + n / 110574
    lon = ll[:, 0] + e / (111320 * np.cos(np.radians(ll[:, 1])))
    X = np.c_[grid, np.ones(len(grid))]
    return [np.linalg.lstsq(X, v, rcond=None)[0].tolist() for v in (lat, lon)]


DEM = M / "dem-glo30"
_dem = []


def height(lat, lon):
    """Height today, metres (Copernicus GLO-30 tiles already on disk; tree tops count). None off the tiles."""
    if not (DEM / f"Copernicus_DSM_COG_10_N{math.floor(lat):02d}_00_E{math.floor(lon):03d}_00_DEM.tif").exists():
        return None
    if not _dem:
        import rasterio
        _dem.append(rasterio.open(DEM / "all.vrt"))
    h = float(next(_dem[0].sample([(lon, lat)]))[0])
    return round(h) if h > -1000 else None


def load_points():
    return json.loads(POINTS.read_text()) if POINTS.exists() else {"sheets": {}, "shifts": [], "repeat": [], "repeat_done": [], "log": []}


# Hooks for blind_mixed.py (14 Dec); the defaults are the behaviour the harm test ran with.
def repeat_due(P, done):
    return False


def undo_is_repeat(P):
    return bool(P["repeat_done"])


def reset_repeats(P):
    P["repeat"] = []


def serve():
    from PIL import Image
    names, sizes = sheet_names(), sheet_sizes()
    page = (HERE.parent / "blind_page_harm_325.html").read_bytes()
    lock, cache = threading.Lock(), {}

    def scale(sid):
        return Image.open(PICS / f"{sid}.jpg").width / sizes[sid][0]

    def state(show=False):
        P = load_points()
        q = queue(P)
        todo = [s for s in q if not P["sheets"].get(s, {}).get("done")]
        if todo and not repeat_due(P, len(q) - len(todo)):
            sid = todo[0]
            if not (PICS / f"{sid}.jpg").exists():
                return {"stage": "missing", "name": names[sid]}
            cache.setdefault(sid, quarters(sid))
            got = P["sheets"].get(sid, {}).get("pairs", [])
            k = scale(sid)
            used = {p["slot"] for p in got} | set(P["sheets"].get(sid, {}).get("skipped", []))
            free = [i for i in range(3) if i not in used]
            if not free:                       # every slot clicked or given up: the sheet is done (13 Dec fix)
                P["sheets"][sid]["done"] = True; POINTS.write_text(json.dumps(P, indent=1)); return state(show)
            slot = free[0]
            spare = P["sheets"].get(sid, {}).get("spare", [])
            quarter = cache[sid][3 if slot in spare else slot]
            follow = view_for(sid, quarter["box"], k, f"{sid}:{slot}", P) if show else None
            if show:
                POINTS.write_text(json.dumps(P, indent=1))
            return {"stage": "click", "map": follow, "id": sid, "name": names[sid], "sheet": q.index(sid) + 1, "of": len(q), "point": len(got) + 1,
                    "slot": slot, "quarter": quarter, "size": list(Image.open(PICS / f"{sid}.jpg").size),
                    "done": [[p["pixel"][0] * k, p["pixel"][1] * k] for p in got]}
        if not P["repeat"]:
            every = [(s, i) for s, v in P["sheets"].items() for i in range(len(v["pairs"]))]
            P["repeat"] = random.Random(SEED).sample(every, min(REPEATS, len(every)))
            POINTS.write_text(json.dumps(P, indent=1))
        n = len(P["repeat_done"])
        if n >= len(P["repeat"]):
            return {"stage": "end"}
        sid, i = P["repeat"][n]
        p = P["sheets"][sid]["pairs"][i]
        k = scale(sid)
        xy = [p["pixel"][0] * k, p["pixel"][1] * k]
        around = [[xy[0] - 400, xy[1] - 400], [xy[0] + 400, xy[1] + 400]]
        view = view_for(sid, around, k, f"repeat:{n}", P) if show else None
        POINTS.write_text(json.dumps(P, indent=1))
        return {"stage": "repeat", "id": sid, "name": names[sid], "n": n + 1, "of": len(P["repeat"]), "mark": xy,
                "size": list(Image.open(PICS / f"{sid}.jpg").size), "map": view}

    def act(a):
        P = load_points()
        st = state()
        P = load_points()
        now = __import__("datetime").datetime.now().isoformat(timespec="seconds")
        if a["do"] == "undo":
            if undo_is_repeat(P):
                P["repeat_done"].pop()
            elif P["log"]:                     # takes back the last point, or the last "leave this sheet"
                sid, what = P["log"].pop()
                v = P["sheets"][sid]
                if what == "point":
                    v["pairs"].pop()
                elif what == "hard":           # takes back a skip, or the swap to the spare quarter
                    if v.get("skipped"):
                        v["skipped"].pop()
                    else:
                        v["spare"] = []
                v["done"] = False
                reset_repeats(P)               # the second look is drawn again, with new shifts
        elif st["stage"] == "click" and a.get("id") == st["id"]:
            sid = st["id"]
            v = P["sheets"].setdefault(sid, {"name": names[sid], "pairs": [], "spare": [], "done": False})
            k = scale(sid)
            if a["do"] == "point":
                assert any(k == f"{sid}:{st['slot']}" for k, _, _ in P["shifts"])
                v["pairs"].append({"slot": st["slot"], "pixel": [round(a["xy"][0] / k, 1), round(a["xy"][1] / k, 1)],
                                   "modern": a["modern"], "feature": a.get("feature"), "t": now})
                v["done"] = len(v["pairs"]) >= PER_SHEET
                P["log"].append([sid, "point"])
            elif a["do"] == "nothing":                 # this quarter is empty: the fourth takes its place, once
                if not v["spare"]:
                    v["spare"] = [st["slot"]]
            elif a["do"] == "hard":                    # box not empty, just hard to find (Tuệ, 8 Dec): spare quarter once,
                if not v["spare"]:                     # after that the box is skipped and the sheet ends short
                    v["spare"] = [st["slot"]]
                else:
                    v.setdefault("skipped", []).append(st["slot"])
                    v["done"] = len(v["pairs"]) + len(v["skipped"]) >= PER_SHEET
                P["log"].append([sid, "hard"])
            elif a["do"] == "leave":
                v["done"] = True
                P["log"].append([sid, "leave"])
        elif st["stage"] == "repeat" and a["do"] == "point":
            P["repeat_done"].append({"of": P["repeat"][len(P["repeat_done"])], "modern": a["modern"], "t": now})
        POINTS.write_text(json.dumps(P, indent=1))
        return {}

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def send(self, body, kind="application/json"):
            if not isinstance(body, bytes):
                body = json.dumps(body).encode()
            self.send_response(200)
            self.send_header("Content-Type", kind)
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            path = self.path.split("?")[0]
            if path == "/":
                return self.send(page, "text/html; charset=utf-8")
            if path == "/height":
                q = dict(x.split("=") for x in self.path.split("?")[1].split("&"))
                with lock:
                    return self.send({"m": height(float(q["lat"]), float(q["lon"]))})
            if path == "/state":
                with lock:
                    return self.send(state(show=True))
            sid = path[len("/pic/"):] if path.startswith("/pic/") else ""
            if sid in names and (PICS / f"{sid}.jpg").exists():
                return self.send((PICS / f"{sid}.jpg").read_bytes(), "image/jpeg")
            self.send_error(404)

        def do_POST(self):
            a = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            with lock:
                self.send(act(a))

    print(f"http://127.0.0.1:{PORT}/", flush=True)
    ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()


def score():
    P, d = load_points(), json.loads((OUT / "draw.json").read_text())
    assert hashlib.sha256(TRIAL.read_bytes()).hexdigest()[:12] == d["trial_sha"]
    before, rows = old(), []
    for sid in queue(P):
        v = P["sheets"].get(sid)
        if not v or len(v["pairs"]) < 2:
            continue
        new, was = misses(sid, v["pairs"], before)
        rows.append((v["name"], len(new), float(np.median(new)), None if was is None else float(np.median(was))))
    left = [v["name"] for v in P["sheets"].values() if v.get("done") and len(v["pairs"]) < 2]
    for r in sorted(rows, key=lambda r: -r[2]):
        print(f"{r[0][:24]:24s} {r[1]} points  published {r[2]:6.0f} m  before {'-' if r[3] is None else round(r[3])}")
    m = np.array([r[2] for r in rows])
    n = len(m)
    trial = {t["sheet"]: t for t in json.loads(TRIAL.read_text())["sheets"]}
    by_name = {t["name"]: t for t in trial.values()}
    over = lambda a, b: min(a[1], b[1]) - max(a[0], b[0]) > 5 and min(a[3], b[3]) - max(a[2], b[2]) > 5
    print("\nspecial cases among the scored (they stay in):")
    for r in rows:
        t, why = by_name[r[0]], []
        if t.get("provisional"):
            why.append("provisional frame")
        if r[0] in LAOS:
            why.append("south Laos sketch")
        twins = [o["name"] for o in trial.values() if o["sheet"] != t["sheet"] and over(t["frame_km"], o["frame_km"])]
        if twins:
            why.append("same ground also on " + ", ".join(twins))
        if why:
            print(f"  {r[0]}: {'; '.join(why)}")
    print(f"\nscored sheets {n} | left (under 2 points): {left}")
    if n < 25:
        return print("fewer than 25 scored: no verdict")
    rng = np.random.default_rng(SEED)
    boot = np.median(rng.choice(m, (10000, n)), axis=1)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    bad = int((m > 600).sum())
    paired = [r for r in rows if r[3] is not None]
    closer = sum(r[2] < r[3] for r in paired)
    p1, p2, p3 = bool(np.median(m) <= 300 and hi <= 400), bool(bad / n <= .2), bool(closer / len(paired) >= .8)
    print(f"1 typical: median {np.median(m):.0f} m, 95% interval {lo:.0f}-{hi:.0f} (bars 300, 400): {'pass' if p1 else 'FAIL'}")
    print(f"2 bad sheets over 600 m: {bad} of {n} (bar 20%): {'pass' if p2 else 'FAIL'}")
    print(f"3 closer than before: {closer} of {len(paired)} (bar 80%): {'pass' if p3 else 'FAIL'}")
    print("VERDICT:", "pass" if p1 and p2 and p3 else "FAIL")
    if P["repeat_done"]:
        rep = []
        for r in P["repeat_done"]:
            sid, i = r["of"]
            a, b = P["sheets"][sid]["pairs"][i]["modern"], r["modern"]
            rep.append(metres(np.array([[a[1], a[0]]]), b[0], b[1])[0])
        print(f"reader's own repeat, {len(rep)} points: median {np.median(rep):.0f} m, worst {max(rep):.0f} m")


if __name__ == "__main__":
    {"draw": draw, "check-score": check_score, "fetch": fetch, "serve": serve, "score": score}[sys.argv[1]]()
