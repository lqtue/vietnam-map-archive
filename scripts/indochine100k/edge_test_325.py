#!/usr/bin/env python3
"""1st edition (series 325): edge check for the sheets left in the grid ground test. Rule: docs/research/grid-test-325.md
('Edge check for the left sheets'). Nothing is written to the site.

    python3 edge_test_325.py prep                  # edges, windows, request count (no network)
    VMA_TILES_R2=1 python3 edge_test_325.py fetch  # live neighbours' crops, tiles host only
    python3 edge_test_325.py render
    python3 edge_test_325.py serve                 # http://127.0.0.1:8807
    python3 edge_test_325.py score"""
import json, math, os, sys, datetime
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
import join_325 as J

ROOT = J.ROOT
E = ROOT / "edge-test-325"
WIN, OUT, PORT, MARK = 4.0, 400, 8807, 200
TS = [0.1, 0.3, 0.5, 0.7, 0.9]
CW, CH = 37.5, 50.0


def windows(rect, side):
    x0, x1, y0, y1 = rect
    out = []
    for t in TS:
        if side in ("E", "W"):
            x, y = (x1 if side == "E" else x0), y0 + t * (y1 - y0)
        else:
            x, y = x0 + t * (x1 - x0), (y1 if side == "N" else y0)
        out.append([x - WIN / 2, x + WIN / 2, y - WIN / 2, y + WIN / 2])
    return out


def prep():
    G = json.loads((J.W / "grid-place.json").read_text())
    T = json.loads((ROOT / "grid-test-325/points.json").read_text())["sheets"]
    left = [s for s, v in T.items() if v.get("done") and len(v["pairs"]) < 2]
    rows = {r["id"]: r for r in G["rows"]}
    new = {tuple(r["cell"]): r for r in G["rows"]}
    liv = {tuple(r["cell"]): r for r in G["live_159"] if r["worst_km"] <= 0.5}
    live = json.loads((ROOT / "first-325/live.json").read_text())
    base = {s["id"]: s["iiif_image"] for s in live["first"]}
    edges, est = [], 0
    for s in left:
        r = rows[s]
        rect, _ = J.new_sheet(r)
        x, y = r["cell"]
        for side, (nx, ny) in {"E": (x + CW, y), "W": (x - CW, y), "N": (x, y + CH), "S": (x, y - CH)}.items():
            k = (round(nx, 1), round(ny, 1))
            if k in new:
                nb = dict(kind="new", id=new[k]["id"], name=new[k]["name"])
            elif k in liv:
                nb = dict(kind="live", id=liv[k]["id"], name=liv[k]["name"], base=base[liv[k]["id"]])
            else:
                continue
            ws = []
            for w in windows(rect, side):
                c = dict(window_km=w)
                if nb["kind"] == "live":
                    M, src = J.live_sheet(live["ann"][nb["id"]])
                    q = J.apply(M, [[w[0], w[2]], [w[1], w[2]], [w[1], w[3]], [w[0], w[3]]])
                    a0 = np.clip(np.floor(q.min(0)) - 40, 0, [src["width"], src["height"]])
                    b0 = np.clip(np.ceil(q.max(0)) + 40, 0, [src["width"], src["height"]])
                    c["live_box"] = [int(a0[0]), int(a0[1]), int(b0[0] - a0[0]), int(b0[1] - a0[1])]
                    bx = c["live_box"]
                    est += math.ceil((bx[0] + bx[2]) / 512 - bx[0] // 512) * math.ceil((bx[1] + bx[3]) / 512 - bx[1] // 512)
                ws.append(c)
            edges.append(dict(key=f"{s[:8]}-{side}", sheet=s, name=r["name"], side=side, nb=nb, windows=ws))
    E.mkdir(exist_ok=True)
    (E / "edges.json").write_text(json.dumps(edges, indent=1, ensure_ascii=False))
    print(len(edges), "edges on", len({e['sheet'] for e in edges}), "sheets;",
          sum(e["nb"]["kind"] == "live" for e in edges), "live neighbours; about", est, "tile requests")
    for e in edges:
        print(" ", e["name"], e["side"], "->", e["nb"]["name"], f"({e['nb']['kind']})")


def fetch():
    assert os.environ.get("VMA_TILES_R2") == "1"
    import requests
    sys.path.insert(0, str(HERE.parents[2] / "work/core"))
    from vma_core import iiif as T
    real, count = requests.get, [0]

    def only(url, *a, **k):
        assert url.startswith("https://tiles.maparchive.vn/"), f"refused: {url}"
        count[0] += 1
        return real(url, *a, **k)
    requests.get = only
    get = T._vma_get

    def only_s(url, *a, **k):            # goes on to requests.get, which counts
        assert url.startswith("https://tiles.maparchive.vn/"), f"refused: {url}"
        return get(url, *a, **k)
    T._vma_get = only_s
    (E / "crops").mkdir(parents=True, exist_ok=True)
    for e in json.loads((E / "edges.json").read_text()):
        if e["nb"]["kind"] != "live":
            continue
        for k, c in enumerate(e["windows"]):
            out = E / "crops" / f"{e['key']}-{k}.jpg"
            x, y, w, h = c["live_box"]
            if out.exists() or w <= 0 or h <= 0:
                continue
            st = {}
            im = T.fetch_crop_level0(e["nb"]["base"], x, y, w, h, max(1, w // 2), stats=st, max_workers=6)
            assert st.get("coverage") == 1.0, (e["key"], k, st)
            im.convert("RGB").save(out, quality=90)
        print(e["name"], e["side"], "| requests so far:", count[0], flush=True)


def render():
    from PIL import Image, ImageDraw
    G = json.loads((J.W / "grid-place.json").read_text())
    rows = {r["id"]: r for r in G["rows"]}
    live = json.loads((ROOT / "first-325/live.json").read_text())
    (E / "views").mkdir(parents=True, exist_ok=True)
    for e in json.loads((E / "edges.json").read_text()):
        rect, Mn = J.new_sheet(rows[e["sheet"]])
        pic = Image.open(J.W / "pictures" / f"{e['sheet']}.jpg")
        if e["nb"]["kind"] == "new":
            nrect, Mb = J.new_sheet(rows[e["nb"]["id"]])
            npic = Image.open(J.W / "pictures" / f"{e['nb']['id']}.jpg")
        else:
            Ml, _ = J.live_sheet(live["ann"][e["nb"]["id"]])
        for k, c in enumerate(e["windows"]):
            x0, x1, y0, y1 = c["window_km"]
            gx, gy = np.meshgrid(np.linspace(x0, x1, OUT), np.linspace(y1, y0, OUT))
            pts = np.c_[gx.ravel(), gy.ravel()]
            tile = np.full((OUT * OUT, 3), 255, np.uint8)
            if e["nb"]["kind"] == "new":
                q = J.apply(Mb, pts)
                s, ok = J.sample(npic, q[:, 0], q[:, 1])
                tile[ok] = s[ok]
            else:
                cp = E / "crops" / f"{e['key']}-{k}.jpg"
                if cp.exists():
                    bx, by, bw, bh = c["live_box"]
                    im = Image.open(cp)
                    q = J.apply(Ml, pts)
                    s, ok = J.sample(im, (q[:, 0] - bx) * im.width / bw, (q[:, 1] - by) * im.height / bh)
                    tile[ok] = s[ok]
            inside = (pts[:, 0] >= rect[0]) & (pts[:, 0] <= rect[1]) & (pts[:, 1] >= rect[2]) & (pts[:, 1] <= rect[3])
            q = J.apply(Mn, pts)
            s, ok = J.sample(pic, q[:, 0], q[:, 1])
            m = inside & ok
            tile[m] = s[m]
            t = Image.fromarray(tile.reshape(OUT, OUT, 3))
            d = ImageDraw.Draw(t)
            if e["side"] in ("E", "W"):
                ex = int(((rect[1] if e["side"] == "E" else rect[0]) - x0) / (x1 - x0) * (OUT - 1))
                d.line([(ex, 0), (ex, 10)], fill=(220, 0, 0), width=2); d.line([(ex, OUT - 11), (ex, OUT - 1)], fill=(220, 0, 0), width=2)
            else:
                ey = int((y1 - (rect[3] if e["side"] == "N" else rect[2])) / (y1 - y0) * (OUT - 1))
                d.line([(0, ey), (10, ey)], fill=(220, 0, 0), width=2); d.line([(OUT - 11, ey), (OUT - 1, ey)], fill=(220, 0, 0), width=2)
            t.save(E / "views" / f"{e['key']}-{k}.jpg", quality=90)
    print("rendered", len(list((E / "views").glob("*.jpg"))))


PAGE = """<!doctype html><meta charset=utf-8><title>edges</title>
<style>body{font:15px system-ui;margin:12px;background:#f4f1ea}#c{position:relative;display:inline-block}
img{width:800px;height:800px;cursor:crosshair;border:1px solid #999;display:block}.d{position:absolute;width:12px;height:12px;
margin:-7px 0 0 -7px;border:2px solid #e00;border-radius:50%;pointer-events:none}.k{background:#222;color:#fff;padding:1px 6px;border-radius:3px}</style>
<h3 id=t></h3><p id=s></p><div id=c><img id=i></div>
<p>Find one river, road, path, coast or sea depth line that crosses the edge (red ticks); not the thin straight grid lines. <b>Click its end on one side, then its end on
the other side.</b> &nbsp;<span class=k>n</span> nothing crosses here &nbsp;<span class=k>u</span> undo</p>
<script>
let q=[],a={},i=0,first=null,hist=[];
const side={E:"east",W:"west",N:"north",S:"south"};
function dot(x,y){const d=document.createElement('div');d.className='d';d.style.left=x+'px';d.style.top=y+'px';document.getElementById('c').appendChild(d)}
function clear(){document.querySelectorAll('.d').forEach(e=>e.remove())}
function show(){clear();first=null;while(i<q.length&&a[q[i].key])i++;
 if(i>=q.length){document.getElementById('t').textContent='All done. Thank you.';document.getElementById('i').style.display='none';return}
 const w=q[i];document.getElementById('t').textContent=`${w.name} | ${w.nb} · spot ${w.k+1} of 5 · ${q.length-Object.keys(a).length} spots left`;
 document.getElementById('s').textContent=`${w.nb} is ${side[w.side]} of ${w.name}.`;
 const im=document.getElementById('i');im.style.display='block';im.src='/v/'+w.key+'.jpg'}
fetch('/q').then(r=>r.json()).then(d=>{q=d.q;a=d.a;show()});
function save(v){const w=q[i];a[w.key]=v;hist.push(w.key);fetch('/a',{method:'POST',body:JSON.stringify({key:w.key,v})});i++;show()}
document.getElementById('i').onclick=e=>{const r=e.target.getBoundingClientRect(),x=(e.clientX-r.left)/2,y=(e.clientY-r.top)/2;
 dot(e.clientX-r.left,e.clientY-r.top);if(!first){first=[x,y];return}save({p:[first,[x,y]]})};
document.onkeydown=e=>{const k=e.key.toLowerCase();
 if(k==='n'&&i<q.length)save({p:null});
 if(k==='u'){if(first){first=null;clear();return}if(hist.length){const key=hist.pop();delete a[key];fetch('/a',{method:'POST',body:JSON.stringify({key,v:null})});i=0;show()}}};
</script>"""


def serve():
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    edges = json.loads((E / "edges.json").read_text())
    q = [dict(key=f"{e['key']}-{k}", name=e["name"], nb=e["nb"]["name"], side=e["side"], k=k) for e in edges for k in range(len(e["windows"]))]
    A = E / "answers.json"
    ans = json.loads(A.read_text()) if A.exists() else {}

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def send(self, body, ct):
            self.send_response(200); self.send_header("Content-Type", ct); self.send_header("Cache-Control", "no-store")
            self.end_headers(); self.wfile.write(body)

        def do_GET(self):
            if self.path == "/":
                self.send(PAGE.encode(), "text/html; charset=utf-8")
            elif self.path == "/q":
                self.send(json.dumps(dict(q=q, a={k: v["v"] for k, v in ans.items()})).encode(), "application/json")
            elif self.path.startswith("/v/"):
                f = E / "views" / Path(self.path).name
                self.send(f.read_bytes(), "image/jpeg") if f.exists() else self.send_error(404)
            else:
                self.send_error(404)

        def do_POST(self):
            d = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            if d["v"] is None:
                ans.pop(d["key"], None)
            else:
                ans[d["key"]] = dict(v=d["v"], t=datetime.datetime.now().isoformat(timespec="seconds"))
            A.write_text(json.dumps(ans, indent=1))
            self.send(b"ok", "text/plain")

    print(f"http://127.0.0.1:{PORT}/")
    ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()


def score():
    edges = {e["key"]: e for e in json.loads((E / "edges.json").read_text())}
    ans = json.loads((E / "answers.json").read_text())
    per = {}
    for key, v in ans.items():
        ek, k = key.rsplit("-", 1)
        e = edges[ek]
        if not v["v"]["p"]:
            continue
        x0, x1, y0, y1 = e["windows"][int(k)]["window_km"]
        (u1, v1), (u2, v2) = v["v"]["p"]
        s = (x1 - x0) / (OUT - 1)
        d = math.hypot((u2 - u1) * s, (v2 - v1) * (y1 - y0) / (OUT - 1)) * 1000
        per.setdefault(e["name"], []).append(dict(nb=e["nb"]["name"], side=e["side"], k=int(k), m=round(d)))
    out = []
    for name in sorted({e["name"] for e in edges.values()}):
        p = per.get(name, [])
        med = float(np.median([x["m"] for x in p])) if p else None
        out.append(dict(name=name, pairs=len(p), median_m=None if med is None else round(med),
                        reading="no reading" if len(p) < 2 else "joins" if med <= MARK else "does not join", detail=p))
    (E / "score.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    for o in out:
        print(f"{o['name']:20} pairs {o['pairs']:2}  median {o['median_m']}  -> {o['reading']}")


if __name__ == "__main__":
    {"prep": prep, "fetch": fetch, "render": render, "serve": serve, "score": score}[sys.argv[1]]()
