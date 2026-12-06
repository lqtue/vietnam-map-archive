#!/usr/bin/env python3
"""1st edition (series 325): look at the joins between newly grid-placed sheets and their live neighbours.
For each pair in grid-place.json (summary E_joins_to_look_at): three 5 x 5 km windows on the shared edge (at 1/4, 1/2,
3/4 of its length). The live neighbour is drawn underneath in its live placement, the new sheet on top inside its frame.
Tuệ answers per pair: y = the drawing runs on across the edge, n = it breaks, s = can't tell.

    python3 join_325.py prep                         # pairs, windows, request count; fetches nothing
    VMA_TILES_R2=1 python3 join_325.py fetch         # neighbour crops, tiles host only
    python3 join_325.py render                       # one picture per pair
    python3 join_325.py serve                        # page on port 8805; answers -> join-325/answers.json"""
import json, math, os, sys, datetime
from pathlib import Path
import numpy as np
from pyproj import Transformer

HERE = Path(__file__).resolve()
ROOT = HERE.parents[2] / "work/indochine-100k"
W = ROOT / "place-61-325"
J = ROOT / "join-325"
B = "+proj=bonne +lat_1=17.1 +lon_0=105.8372291667 +ellps=clrk80ign +units=m +no_defs"
FWD = Transformer.from_crs("+proj=longlat +ellps=clrk80ign +no_defs", B, always_xy=True)
INV = Transformer.from_crs(B, "+proj=longlat +ellps=clrk80ign +no_defs", always_xy=True)
WIN, OUT, PORT = 5.0, 400, 8805          # km per window side, output px per window side


def affine(src, dst):
    X = np.c_[np.array(src, float), np.ones(len(src))]
    return np.linalg.lstsq(X, np.array(dst, float), rcond=None)[0]


def apply(M, pts):
    pts = np.atleast_2d(np.array(pts, float))
    return np.c_[pts, np.ones(len(pts))] @ M


def new_sheet(r):
    """km rectangle (x0, x1, y0, y1) and km -> half-size px map."""
    km = [g["km"] for g in r["gcps"]]
    px = [[g["px"][0] / 2, g["px"][1] / 2] for g in r["gcps"]]
    xs, ys = [k[0] for k in km], [k[1] for k in km]
    return (min(xs), max(xs), min(ys), max(ys)), affine(km, px)


def live_sheet(ann):
    f = ann["items"][0]["body"]["features"]
    px = [p["properties"]["resourceCoords"] for p in f]
    kmp = [[v / 1000 for v in FWD.transform(*p["geometry"]["coordinates"])] for p in f]
    return affine(kmp, px), ann["items"][0]["target"]["source"]


def windows(rect, side):
    x0, x1, y0, y1 = rect
    out = []
    for t in (0.25, 0.5, 0.75):
        if side in ("E", "W"):
            x = x1 if side == "E" else x0
            y = y0 + t * (y1 - y0)
        else:
            y = y1 if side == "N" else y0
            x = x0 + t * (x1 - x0)
        out.append([x - WIN / 2, x + WIN / 2, y - WIN / 2, y + WIN / 2])
    return out


def prep():
    G = json.loads((W / "grid-place.json").read_text())
    live = json.loads((ROOT / "first-325/live.json").read_text())
    byname = {s["name"]: s for s in live["first"]}
    cells = {r["name"]: r["cell"] for r in G["live_159"]}
    rows = {r["name"]: r for r in G["rows"]}
    pairs, est = [], 0
    for name, nbrs in G["summary"]["E_joins_to_look_at"]:
        r = rows[name]
        rect, _ = new_sheet(r)
        cx, cy = r["cell"]
        for nb in nbrs:
            lx, ly = cells[nb]
            side = "E" if lx > cx else "W" if lx < cx else "N" if ly > cy else "S"
            s = byname[nb]
            M, src = live_sheet(live["ann"][s["id"]])
            crops = []
            for w in windows(rect, side):
                c = apply(M, [[w[0], w[2]], [w[1], w[2]], [w[1], w[3]], [w[0], w[3]]])
                a0, b0 = np.floor(c.min(0)) - 40, np.ceil(c.max(0)) + 40
                a0 = np.clip(a0, 0, [src["width"], src["height"]]); b0 = np.clip(b0, 0, [src["width"], src["height"]])
                box = [int(a0[0]), int(a0[1]), int(b0[0] - a0[0]), int(b0[1] - a0[1])]
                crops.append(dict(window_km=w, live_box=box))
                if box[2] > 0 and box[3] > 0:
                    est += math.ceil((box[0] + box[2]) / 512 - box[0] // 512) * math.ceil((box[1] + box[3]) / 512 - box[1] // 512)
            pairs.append(dict(key=f"{r['id'][:8]}-{s['id'][:8]}", new=name, new_id=r["id"], live=nb, live_id=s["id"],
                              live_base=s["iiif_image"], side=side, crops=crops))
    J.mkdir(exist_ok=True)
    (J / "pairs.json").write_text(json.dumps(pairs, indent=1, ensure_ascii=False))
    print(len(pairs), "pairs;", len({p['live_id'] for p in pairs}), "neighbour sheets; about", est, "tile requests (+1 info each)")


def fetch():
    assert os.environ.get("VMA_TILES_R2") == "1", "set VMA_TILES_R2=1: crops come from the tiles host only"
    import requests
    sys.path.insert(0, str(HERE.parents[2] / "work/core"))
    from vma_core import iiif as T
    real, count = requests.get, [0]

    def only_tiles(url, *a, **k):
        assert url.startswith("https://tiles.maparchive.vn/"), f"refused: {url}"
        count[0] += 1
        return real(url, *a, **k)
    requests.get = only_tiles
    get = T._vma_get

    def only_tiles_session(url, *a, **k):
        assert url.startswith("https://tiles.maparchive.vn/"), f"refused: {url}"
        count[0] += 1
        return get(url, *a, **k)
    T._vma_get = only_tiles_session
    (J / "crops").mkdir(parents=True, exist_ok=True)
    for p in json.loads((J / "pairs.json").read_text()):
        for k, c in enumerate(p["crops"]):
            out = J / "crops" / f"{p['key']}-{k}.jpg"
            x, y, w, h = c["live_box"]
            if out.exists() or w <= 0 or h <= 0:
                continue
            stats = {}
            im = T.fetch_crop_level0(p["live_base"], x, y, w, h, max(1, w // 2), stats=stats, max_workers=6)
            assert stats.get("coverage") == 1.0, (p["key"], k, stats)
            im.convert("RGB").save(out, quality=90)
        print(p["new"], "|", p["live"], "| requests so far:", count[0], flush=True)


def sample(img, u, v):
    """Nearest-pixel sample of a PIL image at float coords; outside -> NaN mask."""
    a = np.asarray(img.convert("RGB"))
    h, w = a.shape[:2]
    ui, vi = np.round(u).astype(int), np.round(v).astype(int)
    ok = (ui >= 0) & (vi >= 0) & (ui < w) & (vi < h)
    out = np.full(u.shape + (3,), 255, np.uint8)
    out[ok] = a[vi[ok], ui[ok]]
    return out, ok


def render():
    from PIL import Image, ImageDraw
    G = json.loads((W / "grid-place.json").read_text())
    rows = {r["id"]: r for r in G["rows"]}
    live = json.loads((ROOT / "first-325/live.json").read_text())
    (J / "views").mkdir(parents=True, exist_ok=True)
    for p in json.loads((J / "pairs.json").read_text()):
        r = rows[p["new_id"]]
        rect, Mn = new_sheet(r)
        Ml, _ = live_sheet(live["ann"][p["live_id"]])
        pic = Image.open(W / "pictures" / f"{p['new_id']}.jpg")
        canvas = Image.new("RGB", (3 * OUT + 20, OUT), "white")
        for k, c in enumerate(p["crops"]):
            x0, x1, y0, y1 = c["window_km"]
            gx, gy = np.meshgrid(np.linspace(x0, x1, OUT), np.linspace(y1, y0, OUT))
            pts = np.c_[gx.ravel(), gy.ravel()]
            tile = np.full((OUT * OUT, 3), 255, np.uint8)
            cp = J / "crops" / f"{p['key']}-{k}.jpg"
            if cp.exists():
                bx, by, bw, bh = c["live_box"]
                im = Image.open(cp)
                q = apply(Ml, pts)
                s, ok = sample(im, (q[:, 0] - bx) * im.width / bw, (q[:, 1] - by) * im.height / bh)
                tile[ok] = s[ok]
            inside = (pts[:, 0] >= rect[0]) & (pts[:, 0] <= rect[1]) & (pts[:, 1] >= rect[2]) & (pts[:, 1] <= rect[3])
            q = apply(Mn, pts)
            s, ok = sample(pic, q[:, 0], q[:, 1])
            m = inside & ok
            tile[m] = s[m]
            t = Image.fromarray(tile.reshape(OUT, OUT, 3))
            d = ImageDraw.Draw(t)
            # short red ticks where the new sheet's frame edge meets the window border
            if p["side"] in ("E", "W"):
                e = (rect[1] if p["side"] == "E" else rect[0]) - x0
                ex = int(e / (x1 - x0) * (OUT - 1))
                d.line([(ex, 0), (ex, 12)], fill=(220, 0, 0), width=2); d.line([(ex, OUT - 13), (ex, OUT - 1)], fill=(220, 0, 0), width=2)
            else:
                e = y1 - (rect[3] if p["side"] == "N" else rect[2])
                ey = int(e / (y1 - y0) * (OUT - 1))
                d.line([(0, ey), (12, ey)], fill=(220, 0, 0), width=2); d.line([(OUT - 13, ey), (OUT - 1, ey)], fill=(220, 0, 0), width=2)
            canvas.paste(t, (k * (OUT + 10), 0))
        canvas.save(J / "views" / f"{p['key']}.jpg", quality=88)
    print("rendered", len(list((J / 'views').glob('*.jpg'))))


PAGE = """<!doctype html><meta charset=utf-8><title>joins</title>
<style>body{font:15px system-ui;margin:12px;background:#f4f1ea}img{max-width:100%;image-rendering:auto;border:1px solid #999}
h2{margin:4px 0}.k{background:#222;color:#fff;padding:1px 6px;border-radius:3px}</style>
<h2 id=t></h2><p id=s></p><img id=i>
<p>Three spots along the edge (red ticks mark it). New sheet on one side, the live neighbour on the other.
<span class=k>y</span> roads, rivers and lines run on across the edge &nbsp; <span class=k>n</span> they break or jump
&nbsp; <span class=k>s</span> can't tell &nbsp; <span class=k>u</span> undo</p>
<script>
let q=[],a={},i=0;
const side={E:"east",W:"west",N:"north",S:"south"};
function show(){while(i<q.length&&a[q[i].key])i++;
 if(i>=q.length){document.getElementById('t').textContent='All done. Thank you.';document.getElementById('i').src='';document.getElementById('s').textContent='';return}
 const p=q[i];document.getElementById('t').textContent=`${p.new} | ${p.live} · ${q.length-Object.keys(a).length} left (this one included)`;
 document.getElementById('s').textContent=`The live sheet ${p.live} is ${side[p.side]} of ${p.new}.`;
 document.getElementById('i').src='/v/'+p.key+'.jpg'}
fetch('/pairs').then(r=>r.json()).then(d=>{q=d.pairs;a=d.answers;show()});
let last=[];
document.onkeydown=e=>{const k=e.key.toLowerCase();if(i>=q.length&&k!=='u')return;
 if('yns'.includes(k)&&k.length==1){const p=q[i];a[p.key]=k;last.push(p.key);
  fetch('/answer',{method:'POST',body:JSON.stringify({key:p.key,a:k})});i++;show()}
 if(k==='u'&&last.length){const key=last.pop();delete a[key];fetch('/answer',{method:'POST',body:JSON.stringify({key,a:null})});i=0;show()}};
</script>"""


def serve():
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    pairs = json.loads((J / "pairs.json").read_text())
    A = J / "answers.json"
    ans = json.loads(A.read_text()) if A.exists() else {}

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def send(self, body, ctype):
            self.send_response(200); self.send_header("Content-Type", ctype); self.send_header("Cache-Control", "no-store")
            self.end_headers(); self.wfile.write(body)

        def do_GET(self):
            if self.path == "/":
                self.send(PAGE.encode(), "text/html; charset=utf-8")
            elif self.path == "/pairs":
                self.send(json.dumps(dict(pairs=[dict(key=p["key"], new=p["new"], live=p["live"], side=p["side"]) for p in pairs],
                                          answers={k: v["a"] for k, v in ans.items()})).encode(), "application/json")
            elif self.path.startswith("/v/"):
                f = J / "views" / Path(self.path).name
                self.send(f.read_bytes(), "image/jpeg") if f.exists() else self.send_error(404)
            else:
                self.send_error(404)

        def do_POST(self):
            d = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            if d["a"] is None:
                ans.pop(d["key"], None)
            else:
                ans[d["key"]] = dict(a=d["a"], t=datetime.datetime.now().isoformat(timespec="seconds"))
            A.write_text(json.dumps(ans, indent=1))
            self.send(b"ok", "text/plain")

    print(f"http://127.0.0.1:{PORT}/")
    ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()


if __name__ == "__main__":
    {"prep": prep, "fetch": fetch, "render": render, "serve": serve}[sys.argv[1]]()
