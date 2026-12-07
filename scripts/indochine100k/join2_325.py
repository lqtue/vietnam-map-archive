#!/usr/bin/env python3
"""1st edition (series 325): join look after the moves. Rule: place-61-325.md ('Join look after the moves').
Both sheets of a pair in their new placement (frame corners on cell corners), unshifted; 3 windows of 5 x 5 km per edge.

    python3 join2_325.py prep                  # pairs + windows; lists crops needed for on-grid live neighbours
    VMA_TILES_R2=1 python3 join2_325.py fetch  # those crops, tiles host only
    python3 join2_325.py render                # one picture per pair
    python3 join2_325.py serve                 # page on port 8821 (join_325's page); answers -> join2-325/answers.json"""
import json, os, sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import join_325 as j1

ROOT = j1.ROOT
O = ROOT / "offgrid-325"
J = ROOT / "join2-325"
CW, CH = 37.5, 50.0
BIG = ["Cua - Sot", "Kralanh (W)", "Ha-Tinh (W)", "Muong- Phine (W)", "Xieng - Khouang (W)", "Phu - Diên (W)", "Pnom Koulen (E)"]
EXTRA = [("Yên - Minh (W)", "Yên - Minh (E)"), ("Ke-Bang (E)", "Tchépone (E)")]
MOVES = ["move-test15.json", "move-eye.json", "move-click17.json", "move-names.json", "move-printfix.json"]


def km(lon, lat):
    x, y = j1.FWD.transform(lon, lat)
    return x / 1000, y / 1000


def placements():
    """id -> dict(name, rect, M (km -> half px), pic path or None, base)"""
    G = json.loads((ROOT / "place-61-325/grid-place.json").read_text())
    live = json.loads((ROOT / "first-325/live-before-write-2026-12-07.json").read_text())
    base = {s["id"]: s["iiif_image"] for s in live["first"]}
    placed = {d["id"]: d for d in json.loads((O / "placed-cells.json").read_text())}
    out = {}

    def put(sid, name, gk, pic, rect=None):
        kmv = [g[1] for g in gk]; px = [[g[0][0] / 2, g[0][1] / 2] for g in gk]
        xs, ys = [k[0] for k in kmv], [k[1] for k in kmv]
        out[sid] = dict(gk=gk, name=name, rect=tuple(rect) if rect else (min(xs), max(xs), min(ys), max(ys)), M=j1.affine(kmv, px), pic=pic, base=base.get(sid))
    for r in G["rows"]:
        if r["id"] in placed:
            put(r["id"], r["name"], [(g["px"], g["km"]) for g in r["gcps"]], ROOT / "place-61-325/pictures" / f"{r['id']}.jpg")
    for f in MOVES:
        for r in json.loads((O / f).read_text())["rows"]:
            if not r["held"]:
                pic = next(p for p in [O / "pictures" / f"{r['id']}.jpg", ROOT / "v3-test-325/pictures" / f"{r['id']}.jpg"] if p.exists())
                put(r["id"], r["name"], [(g["px"], g["km"]) for g in r["gcps"]], pic)
    for oddf in [O / "odd7/place.json", ROOT / "rest12/place.json", ROOT / "last4/place.json", ROOT / "sheet22/place.json"]:
        if not oddf.exists():
            continue
        for r in json.loads(oddf.read_text()):
            if r.get("held"):
                continue
            pic = next(p for p in [O / "pictures" / f"{r['id']}.jpg", ROOT / "v3-test-325/pictures" / f"{r['id']}.jpg",
                                   ROOT / "place-61-325/pictures" / f"{r['id']}.jpg"] if p.exists())
            put(r["id"], r["name"], [(g["px"], g["km"]) for g in r["gcps"]], pic, r.get("rect_km") if "frame_km" in r else None)
    for sid, d in placed.items():
        if sid in out:
            continue
        feats = live["ann"][sid]["items"][0]["body"]["features"]
        gk = []
        for ft in feats:
            x, y = km(*ft["geometry"]["coordinates"])
            gk.append((ft["properties"]["resourceCoords"], [CW * round(x / CW), CH * round(y / CH)]))
        put(sid, d["name"], gk, None)
    return out


def prep():
    P = placements()
    byname = {v["name"]: k for k, v in P.items()}
    cell = {d["id"]: tuple(d["cell"]) for d in json.loads((O / "placed-cells.json").read_text())}
    bycell = {c: i for i, c in cell.items()}
    pairs, seen = [], set()

    def add(a, b):
        key = tuple(sorted([a, b]))
        if key in seen:
            return
        seen.add(key)
        (ax, ay), (bx, by) = cell[a], cell[b]
        side = "E" if bx > ax else "W" if bx < ax else "N" if by > ay else "S"
        wins = j1.windows(P[a]["rect"], side)
        crops = []
        for k, w in enumerate(wins):
            c = {}
            for sid in (a, b):
                if P[sid]["pic"] is None:
                    q = j1.apply(P[sid]["M"], [[w[0], w[2]], [w[1], w[2]], [w[1], w[3]], [w[0], w[3]]]) * 2
                    a0, b0 = np.floor(q.min(0)) - 80, np.ceil(q.max(0)) + 80
                    c[sid] = [int(a0[0]), int(a0[1]), int(b0[0] - a0[0]), int(b0[1] - a0[1])]
            crops.append(dict(window_km=w, boxes=c))
        pairs.append(dict(key=f"{a[:8]}-{b[:8]}", a=a, b=b, new=P[a]["name"], live=P[b]["name"], side=side, crops=crops))
    for n in BIG:
        a = byname[n]
        x, y = cell[a]
        for dx, dy in [(CW, 0), (-CW, 0), (0, CH), (0, -CH)]:
            b = bycell.get((round(x + dx, 1), round(y + dy, 1)))
            if b:
                add(a, b)
    for n1, n2 in EXTRA:
        add(byname[n1], byname[n2])
    J.mkdir(exist_ok=True)
    (J / "pairs.json").write_text(json.dumps(pairs, indent=1, ensure_ascii=False))
    nb = sum(len(c["boxes"]) for p in pairs for c in p["crops"])
    print(len(pairs), "pairs;", nb, "crops to fetch")


def prep_odd():
    """Edges of the 7 odd frames with placed neighbours (and each other): rect sides that touch over more than 3 km."""
    P = placements()
    src = {"join4-325": ROOT / "rest12/place.json", "join5-325": ROOT / "last4/place.json", "join7-325": ROOT / "sheet22/place.json"}.get(J.name, O / "odd7/place.json")
    odd = [r["id"] for r in json.loads(src.read_text()) if not r.get("held")]
    if J.name == "join6-325":
        src = ROOT / "last4/place.json"
        odd = [r["id"] for r in json.loads(src.read_text()) if r["name"] == "Ron (W)" and not r.get("held")]
    pairs, seen = [], set()
    for a in odd:
        ra = P[a]["rect"]
        for b, o in P.items():
            if b == a or tuple(sorted([a, b])) in seen:
                continue
            rb = o["rect"]
            oy = min(ra[3], rb[3]) - max(ra[2], rb[2]); ox = min(ra[1], rb[1]) - max(ra[0], rb[0])
            side = ("E" if abs(ra[1] - rb[0]) < .6 and oy > 3 else "W" if abs(ra[0] - rb[1]) < .6 and oy > 3 else
                    "N" if abs(ra[3] - rb[2]) < .6 and ox > 3 else "S" if abs(ra[2] - rb[3]) < .6 and ox > 3 else None)
            if not side:
                continue
            seen.add(tuple(sorted([a, b])))
            # windows on the shared part of the edge
            if side in ("E", "W"):
                lo, hi = max(ra[2], rb[2]), min(ra[3], rb[3]); x = ra[1] if side == "E" else ra[0]
                wins = [[x - 2.5, x + 2.5, y - 2.5, y + 2.5] for y in (lo + t * (hi - lo) for t in (.25, .5, .75))]
            else:
                lo, hi = max(ra[0], rb[0]), min(ra[1], rb[1]); y = ra[3] if side == "N" else ra[2]
                wins = [[x - 2.5, x + 2.5, y - 2.5, y + 2.5] for x in (lo + t * (hi - lo) for t in (.25, .5, .75))]
            crops = []
            for w in wins:
                c = {}
                for sid in (a, b):
                    if P[sid]["pic"] is None:
                        q = j1.apply(P[sid]["M"], [[w[0], w[2]], [w[1], w[2]], [w[1], w[3]], [w[0], w[3]]]) * 2
                        a0, b0 = np.floor(q.min(0)) - 80, np.ceil(q.max(0)) + 80
                        c[sid] = [int(a0[0]), int(a0[1]), int(b0[0] - a0[0]), int(b0[1] - a0[1])]
                crops.append(dict(window_km=w, boxes=c))
            pairs.append(dict(key=f"{a[:8]}-{b[:8]}", a=a, b=b, new=P[a]["name"], live=o["name"], side=side, crops=crops))
    J.mkdir(exist_ok=True)
    (J / "pairs.json").write_text(json.dumps(pairs, indent=1, ensure_ascii=False))
    print(len(pairs), "pairs;", sum(len(c["boxes"]) for p in pairs for c in p["crops"]), "crops to fetch")


def fetch():
    assert os.environ.get("VMA_TILES_R2") == "1", "set VMA_TILES_R2=1"
    import requests
    sys.path.insert(0, str(j1.HERE.parents[2] / "work/core"))
    from vma_core import iiif as I
    real, count = requests.get, [0]

    def only(url, *a, **k):
        assert url.startswith("https://tiles.maparchive.vn/"), f"refused: {url}"
        count[0] += 1
        return real(url, *a, **k)
    requests.get = only
    get = I._vma_get

    def only_s(url, *a, **k):
        assert url.startswith("https://tiles.maparchive.vn/"), f"refused: {url}"
        count[0] += 1
        return get(url, *a, **k)
    I._vma_get = only_s
    P = placements()
    (J / "crops").mkdir(parents=True, exist_ok=True)
    size = {}
    for p in json.loads((J / "pairs.json").read_text()):
        for k, c in enumerate(p["crops"]):
            for sid, (x, y, w, h) in c["boxes"].items():
                out = J / "crops" / f"{p['key']}-{k}-{sid[:8]}.jpg"
                if out.exists():
                    continue
                if sid not in size:
                    info = I.get_image_info(P[sid]["base"]); size[sid] = (info["width"], info["height"])
                Wd, Ht = size[sid]
                X0, Y0, X1, Y1 = max(0, x), max(0, y), min(Wd, x + w), min(Ht, y + h)
                if X1 <= X0 or Y1 <= Y0:
                    continue
                im = I.fetch_crop_level0(P[sid]["base"], X0, Y0, X1 - X0, Y1 - Y0, max(1, (X1 - X0) // 2), max_workers=6)
                im.convert("RGB").save(out, quality=90)
                (J / "crops" / f"{p['key']}-{k}-{sid[:8]}.box").write_text(json.dumps([X0, Y0, X1 - X0, Y1 - Y0]))
        print(p["new"], "|", p["live"], "| requests so far:", count[0], flush=True)


def render():
    from PIL import Image, ImageDraw
    P = placements()
    OUT = j1.OUT
    (J / "views").mkdir(parents=True, exist_ok=True)
    pics = {}
    for p in json.loads((J / "pairs.json").read_text()):
        canvas = Image.new("RGB", (3 * OUT + 20, OUT), "white")
        for k, c in enumerate(p["crops"]):
            x0, x1, y0, y1 = c["window_km"]
            gx, gy = np.meshgrid(np.linspace(x0, x1, OUT), np.linspace(y1, y0, OUT))
            pts = np.c_[gx.ravel(), gy.ravel()]
            tile = np.full((OUT * OUT, 3), 255, np.uint8)
            for sid in (p["b"], p["a"]):              # neighbour first, the moved sheet on top
                S = P[sid]
                r = S["rect"]
                inside = (pts[:, 0] >= r[0]) & (pts[:, 0] <= r[1]) & (pts[:, 1] >= r[2]) & (pts[:, 1] <= r[3])
                q = j1.apply(S["M"], pts)
                if S["pic"] is not None:
                    if sid not in pics:
                        pics[sid] = Image.open(S["pic"])
                    s, ok = j1.sample(pics[sid], q[:, 0], q[:, 1])
                else:
                    f = J / "crops" / f"{p['key']}-{k}-{sid[:8]}.jpg"
                    if not f.exists():
                        continue
                    bx, by, bw, bh = json.loads(f.with_suffix(".box").read_text())
                    im = Image.open(f)
                    s, ok = j1.sample(im, (2 * q[:, 0] - bx) * im.width / bw, (2 * q[:, 1] - by) * im.height / bh)
                m = inside & ok
                tile[m] = s[m]
            t = Image.fromarray(tile.reshape(OUT, OUT, 3))
            d = ImageDraw.Draw(t)
            r = P[p["a"]]["rect"]
            if p["side"] in ("E", "W"):
                ex = int(((r[1] if p["side"] == "E" else r[0]) - x0) / (x1 - x0) * (OUT - 1))
                d.line([(ex, 0), (ex, 12)], fill=(220, 0, 0), width=2); d.line([(ex, OUT - 13), (ex, OUT - 1)], fill=(220, 0, 0), width=2)
            else:
                ey = int((y1 - (r[3] if p["side"] == "N" else r[2])) / (y1 - y0) * (OUT - 1))
                d.line([(0, ey), (12, ey)], fill=(220, 0, 0), width=2); d.line([(OUT - 13, ey), (OUT - 1, ey)], fill=(220, 0, 0), width=2)
            canvas.paste(t, (k * (OUT + 10), 0))
        canvas.save(J / "views" / f"{p['key']}.jpg", quality=88)
    print("rendered", len(list((J / "views").glob("*.jpg"))))


def serve():
    j1.J, j1.PORT = J, {"join3-325": 8822, "join4-325": 8823, "join5-325": 8825, "join6-325": 8826, "join7-325": 8828}.get(J.name, 8821)
    j1.serve()


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "odd":
        J = ROOT / "join3-325"
    if len(sys.argv) > 2 and sys.argv[2] == "rest":
        J = ROOT / "join4-325"
    if len(sys.argv) > 2 and sys.argv[2] == "last":
        J = ROOT / "join5-325"
    if len(sys.argv) > 2 and sys.argv[2] == "s22":
        J = ROOT / "join7-325"
    if len(sys.argv) > 2 and sys.argv[2] == "ron":
        J = ROOT / "join6-325"
    {"prep_odd": prep_odd, "prep": prep, "fetch": fetch, "render": render, "serve": serve}[sys.argv[1]]()
