#!/usr/bin/env python3
"""Reader repeatability on the 2nd-edition blind test. Rule: docs/research/repeat-561.md.
Page code and fit are blind_561's (hidden 0.8-2.0 km shift on TODAY). Nothing is fetched: pictures are copied from blind-561/pics.
Run from anywhere:  python3 scripts/indochine100k/repeat_561.py <command>
draw    once, after the rule is committed: 20 sheets, one point each -> work/indochine-100k/repeat-561/draw.json
serve   click page, http://127.0.0.1:8812/
score   [points.json]  the measures and the verdict"""
import json, math, random, shutil, sys, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
import blind_561 as B

ROOT = HERE.parents[2] / "work/indochine-100k"
W = ROOT / "repeat-561"
SRC = B.OUT                                  # blind-561: the first clicks and the pictures
SEED, N, PORT, BOX_M = "561:repeat", 20, 8812, 1500.0
MEDIAN_BAR, SLIP_M, SLIP_MAX = 60.0, 500.0, 2
B.PICS = W / "pictures"
POINTS = W / "points.json"


def first():
    return json.loads((SRC / "points.json").read_text())


def scored(P):
    return sorted(s for s, v in P["sheets"].items() if len(v["pairs"]) >= 2)


def m_per_px(sid, px):
    """ground metres per scan pixel at px (full size), from the placement."""
    f = B.warp(B.published(sid))
    a, b = f([px, [px[0] + 20, px[1]]])
    lat = (a[1] + b[1]) / 2
    return math.hypot((b[0] - a[0]) * 111320 * math.cos(math.radians(lat)), (b[1] - a[1]) * 110574) / 20


def draw():
    out = W / "draw.json"
    assert not out.exists(), "the draw is made once"
    P = first()
    pool = scored(P)
    assert (len(pool), sum(len(P["sheets"][s]["pairs"]) for s in pool)) == (27, 80), "not the 27 scored sheets"
    rng = random.Random(SEED)
    names, sizes = B.sheet_names(), B.sheet_sizes()
    W.mkdir(exist_ok=True)
    (W / "pictures").mkdir(exist_ok=True)
    items = []
    for sid in rng.sample(pool, N):
        i = rng.randrange(len(P["sheets"][sid]["pairs"]))
        p = P["sheets"][sid]["pairs"][i]
        shutil.copy(SRC / "pics" / f"{sid}.jpg", W / "pictures" / f"{sid}.jpg")
        k = __import__("PIL.Image", fromlist=["Image"]).open(W / "pictures" / f"{sid}.jpg").width / sizes[sid][0]
        half = BOX_M / 2 / m_per_px(sid, p["pixel"]) * k                       # half the box, picture pixels
        c = np.array(p["pixel"]) * k + np.array([rng.uniform(-.3, .3), rng.uniform(-.3, .3)]) * 2 * half
        box = [[float(c[0] + sx * half), float(c[1] + sy * half)] for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        items.append({"sheet": sid, "name": names[sid], "index": i, "box": box})
    out.write_text(json.dumps({"seed": SEED, "n": N, "box_m": BOX_M, "items": items}, indent=1))
    for n, it in enumerate(items, 1):
        print(f"{n:2d} {it['name']} (point {it['index'] + 1} of {len(P['sheets'][it['sheet']]['pairs'])})")


def load():
    return json.loads(POINTS.read_text()) if POINTS.exists() else {"repeats": {}, "order": [], "shifts": [], "log": []}


def serve():
    from PIL import Image
    D = json.loads((W / "draw.json").read_text())["items"]
    names, sizes = B.sheet_names(), B.sheet_sizes()
    page = (HERE.parent / "repeat_page_561.html").read_bytes()
    lock = threading.Lock()

    def scale(sid):
        return Image.open(B.PICS / f"{sid}.jpg").width / sizes[sid][0]

    def state(show=False):
        P = load()
        n = next((i for i in range(len(D)) if str(i) not in P["repeats"]), None)
        if n is None:
            return {"stage": "end"}
        it = D[n]
        sid, k = it["sheet"], scale(it["sheet"])
        c = np.mean(it["box"], axis=0).tolist()
        view = B.view_for(sid, np.array(it["box"]), k, f"repeat:{n}", P) if show else None
        if show:
            POINTS.write_text(json.dumps(P, indent=1))
        # same fields the blind-test page reads; the "quarter" is the red box
        return {"stage": "click", "map": view, "id": sid, "name": it["name"], "sheet": n + 1, "of": len(D), "point": 1, "slot": n,
                "quarter": {"quarter": "red box", "box": it["box"], "spots": [c]},
                "size": list(Image.open(B.PICS / f"{sid}.jpg").size), "done": [], "n": n}

    def act(a):
        st = state()
        P = load()
        now = __import__("datetime").datetime.now().isoformat(timespec="seconds")
        if a["do"] == "undo":
            if P["order"]:
                P["repeats"].pop(str(P["order"].pop()), None)
        elif st["stage"] == "click" and a.get("id") == st["id"]:
            n, k = st["n"], scale(st["id"])
            if a["do"] == "point":
                assert any(s[0] == f"repeat:{n}" for s in P["shifts"]), "no shift was drawn for this point"
                P["repeats"][str(n)] = {"sheet": st["id"], "pixel": [round(a["xy"][0] / k, 1), round(a["xy"][1] / k, 1)],
                                        "modern": a["modern"], "t": now}
                P["order"].append(n)
            elif a["do"] == "leave":                  # cannot tell which feature it was
                P["repeats"][str(n)] = {"sheet": st["id"], "cannot": True, "t": now}
                P["order"].append(n)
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
                    return self.send({"m": B.height(float(q["lat"]), float(q["lon"]))})
            if path == "/state":
                with lock:
                    return self.send(state(show=True))
            sid = path[len("/pic/"):] if path.startswith("/pic/") else ""
            if sid in names and (B.PICS / f"{sid}.jpg").exists():
                return self.send((B.PICS / f"{sid}.jpg").read_bytes(), "image/jpeg")
            self.send_error(404)

        def do_POST(self):
            a = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            with lock:
                self.send(act(a))

    print(f"http://127.0.0.1:{PORT}/", flush=True)
    ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()


def ground(sid, px):
    return B.warp(B.published(sid))(px)             # rows of lon, lat


def score(file=None):
    P1, R = first(), json.loads(Path(file).read_text()) if file else load()
    D = json.loads((W / "draw.json").read_text())["items"]
    before = B.old() if B.BEFORE.exists() else {}
    rows, cannot = [], []
    for n, it in enumerate(D):
        r = R["repeats"].get(str(n))
        if r is None:
            continue
        sid, v = it["sheet"], P1["sheets"][it["sheet"]]
        if r.get("cannot"):
            cannot.append(it["name"])
            continue
        p1 = v["pairs"][it["index"]]
        t1, t2 = p1["modern"], r["modern"]
        d_mod = float(B.metres(np.array([[t1[1], t1[0]]]), t2[0], t2[1])[0])
        g = ground(sid, [p1["pixel"], r["pixel"]])
        d_old = float(B.metres(g[:1], g[1, 1], g[1, 0])[0])
        m1 = float(B.misses(sid, [p1], before)[0][0])
        m2 = float(B.misses(sid, [{"pixel": r["pixel"], "modern": t2}], before)[0][0])
        first_all = list(B.misses(sid, v["pairs"], before)[0])
        swapped = list(first_all)
        swapped[it["index"]] = m2
        rows.append(dict(name=it["name"], d_mod=d_mod, d_old=d_old, miss1=m1, miss2=m2, sheet1=float(np.median(first_all)),
                         sheet2=float(np.median(swapped)), sid=sid, i=it["index"], m2=m2))
    print(f"{'sheet':24s} {'repeat':>8s} {'old-sheet':>9s} {'miss 1':>7s} {'miss 2':>7s} {'sheet median 1 -> 2':>20s}")
    for r in sorted(rows, key=lambda r: -r["d_mod"]):
        print(f"{r['name'][:24]:24s} {r['d_mod']:7.0f} m {r['d_old']:7.0f} m {r['miss1']:6.0f} {r['miss2']:7.0f}   {r['sheet1']:7.0f} -> {r['sheet2']:.0f}")
    for c in cannot:
        print(f"{c[:24]:24s}  x: cannot tell which feature")
    d = np.array([r["d_mod"] for r in rows])
    done = len(rows) + len(cannot)
    print(f"\nanswered {len(rows)}, cannot tell {len(cannot)}, not yet {len(D) - done} (of {len(D)})")
    if not rows:
        return
    over = int((d > SLIP_M).sum()) + len(cannot)
    print(f"repeat distance: median {np.median(d):.0f} m, p90 {np.percentile(d, 90):.0f} m, max {d.max():.0f} m; over {SLIP_M:.0f} m: {over} (incl. {len(cannot)} x)")
    print(f"old-sheet distance: median {np.median([r['d_old'] for r in rows]):.0f} m, max {max(r['d_old'] for r in rows):.0f} m")
    print(f"change in a point's miss (repeat - first): median |change| {np.median([abs(r['miss2'] - r['miss1']) for r in rows]):.0f} m; "
          f"in its sheet's median miss: median |change| {np.median([abs(r['sheet2'] - r['sheet1']) for r in rows]):.0f} m, max {max(abs(r['sheet2'] - r['sheet1']) for r in rows):.0f} m")
    # sensitivity, not a verdict: the blind test's three parts with the repeats replacing their first clicks
    swap = {(r["sid"], r["i"]): r["m2"] for r in rows}
    sh1, sh2, was = [], [], []
    for sid in B.queue(P1):
        v = P1["sheets"].get(sid)
        if not v or len(v["pairs"]) < 2:
            continue
        new, b = B.misses(sid, v["pairs"], before)
        alt = [swap.get((sid, i), x) for i, x in enumerate(new)]
        sh1.append(float(np.median(new)))
        sh2.append(float(np.median(alt)))
        was.append(None if b is None else float(np.median(b)))
    s1, s2 = np.array(sh1), np.array(sh2)
    pair = [(a, b) for a, b in zip(sh2, was) if b is not None]
    print(f"sensitivity, {len(s1)} sheets, repeats replace first clicks: median sheet miss {np.median(s1):.0f} -> {np.median(s2):.0f} m; "
          f"over 600 m {int((s1 > 600).sum())} -> {int((s2 > 600).sum())}; closer than before {sum(a < b for a, b in pair)} of {len(pair)}")
    if len(rows) + len(cannot) < 18:
        return print("fewer than 18 answered or x: no verdict")
    p1, p2 = bool(np.median(d) <= MEDIAN_BAR), over <= SLIP_MAX
    print(f"1 median repeat distance {np.median(d):.0f} m (bar {MEDIAN_BAR:.0f}): {'pass' if p1 else 'FAIL'}")
    print(f"2 over {SLIP_M:.0f} m: {over} of {len(D)} (bar {SLIP_MAX}): {'pass' if p2 else 'FAIL'}")
    print("VERDICT:", "pass" if p1 and p2 else "FAIL", "(reader noise, not a new verdict on the blind test)")


if __name__ == "__main__":
    {"draw": draw, "serve": serve, "score": score}[sys.argv[1]](*sys.argv[2:])
