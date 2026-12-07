#!/usr/bin/env python3
"""1st edition (series 325): look at the biggest real moves of the write package before anything goes live.
The 6 sheets whose placement (not the shared shift) changes most against live. Each is drawn from the local half
picture through the candidate placement (shift included) over today's imagery; live outline red, candidate blue.
127.0.0.1 only; the server downloads nothing (base tiles load in the browser). Marks -> dryrun-325/look.json.

    python3 look_325.py      -> http://127.0.0.1:8827/"""
import io, json, sys, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import numpy as np
from PIL import Image
from pyproj import Transformer
from scipy.ndimage import map_coordinates

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
import join2_325 as j2, place_grid_325 as pg, blind_561 as B
import dryrun_325 as D

ROOT = D.ROOT
OUT = D.OUT / "look.json"
PICS = [ROOT / d for d in ["place-61-325/pictures", "offgrid-325/pictures", "v3-test-325/pictures"]]
M2L = Transformer.from_crs("EPSG:3857", "EPSG:4326", always_xy=True)
L2M = Transformer.from_crs("EPSG:4326", "EPSG:3857", always_xy=True)
LOCK = threading.Lock()


def sheets():
    un = {o["id"]: o for o in json.loads((D.OUT / "unshifted/report.json").read_text())["sheets"]}
    live = [o for o in un.values() if o.get("change_median_m") is not None]
    top = sorted(live, key=lambda o: -o["change_median_m"])[:6]
    return [o["id"] for o in top]


def render(sid, P, live):
    d = P[sid]
    X = np.array([[g[0][0], g[0][1]] for g in d["gk"]], float); K = np.array([g[1] for g in d["gk"]], float)
    Ai = np.linalg.lstsq(np.c_[K, np.ones(len(K))], X, rcond=None)[0]
    x0, x1, y0, y1 = d["rect"]
    corners = [D.shift(*pg.ll(x, y)) for x, y in [(x0, y1), (x1, y1), (x1, y0), (x0, y0)]]
    lons, lats = zip(*corners)
    pad = 0.04
    W_, S_, E_, N_ = min(lons) - pad, min(lats) - pad, max(lons) + pad, max(lats) + pad
    mx0, my0 = L2M.transform(W_, S_); mx1, my1 = L2M.transform(E_, N_)
    w = 1600; h = int(w * (my1 - my0) / (mx1 - mx0))
    gx, gy = np.meshgrid(np.linspace(mx0, mx1, w), np.linspace(my1, my0, h))
    lon, lat = M2L.transform(gx.ravel(), gy.ravel())
    lon = lon - D.SHIFT[0] / (111320 * np.cos(np.radians(lat))); lat = lat - D.SHIFT[1] / 110574
    bx, by = pg.FWD.transform(lon, lat); bx, by = bx / 1000, by / 1000
    inside = (bx >= x0) & (bx <= x1) & (by >= y0) & (by <= y1)
    px = np.c_[bx, by, np.ones(len(bx))] @ Ai / 2                        # half picture
    pic = next(p / f"{sid}.jpg" for p in PICS if (p / f"{sid}.jpg").exists())
    im = np.asarray(Image.open(pic).convert("RGB"))
    rgb = np.stack([map_coordinates(im[:, :, c], [px[:, 1], px[:, 0]], order=1, cval=255) for c in range(3)], 1)
    a = np.where(inside, 255, 0)
    out = np.c_[rgb, a].reshape(h, w, 4).astype(np.uint8)
    buf = io.BytesIO(); Image.fromarray(out, "RGBA").save(buf, "PNG")
    liveq = None
    if sid in live["ann"]:
        fr = np.c_[np.array([[x0, y1], [x1, y1], [x1, y0], [x0, y0]]), np.ones(4)] @ Ai
        liveq = [[float(b), float(a_)] for a_, b in B.warp(live["ann"][sid])(fr)]
    return buf.getvalue(), dict(bounds=[[S_, W_], [N_, E_]], cand=[[la, lo] for lo, la in corners], live=liveq)


PAGE = """<!doctype html><meta charset=utf-8><title>1st edition: biggest moves</title>
<link rel=stylesheet href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"><script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<style>body{margin:0;font:15px system-ui;background:#111;color:#eee}#top{padding:8px 12px}#map{height:calc(100vh - 60px)}#k{color:#9ab}</style>
<div id=top><b id=t></b> <span id=i></span><br><span id=k>y = in the right place · n = wrong · s = can't tell · u = undo · o = scan opacity · m = imagery / street map · red dashed = live now, blue = candidate</span></div><div id=map></div>
<script>
const map=L.map('map');const sat=L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',{maxZoom:19}).addTo(map);
const osm=L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19});let base=0,op=[0.7,0.35,1,0],oi=0,layers=[],S;
async function load(){S=await (await fetch('/state')).json();layers.forEach(l=>map.removeLayer(l));layers=[];
 if(S.end){document.getElementById('t').textContent='All done';document.getElementById('i').textContent=S.counts;return}
 document.getElementById('t').textContent=S.name;document.getElementById('i').textContent=`${S.n} of ${S.of} · moves ${S.move} m against live`;
 const img=L.imageOverlay('/img?sid='+S.sid,S.bounds,{opacity:op[oi]}).addTo(map);layers.push(img);
 layers.push(L.polygon(S.cand,{color:'#39f',fill:false,weight:2}).addTo(map));
 if(S.live){layers.push(L.polygon(S.live,{color:'#f33',fill:false,weight:2,dashArray:'6 6'}).addTo(map));map.fitBounds(L.latLngBounds(S.live.concat(S.cand)))}else map.fitBounds(S.bounds)}
async function act(a){await fetch('/act',{method:'POST',body:JSON.stringify({a,sid:S&&S.sid})});load()}
onkeydown=e=>{if('yns'.includes(e.key))act(e.key);else if(e.key=='u')act('undo');
 else if(e.key=='o'){oi=(oi+1)%op.length;layers[0]&&layers[0].setOpacity(op[oi])}
 else if(e.key=='m'){if(base){map.removeLayer(osm);sat.addTo(map)}else{map.removeLayer(sat);osm.addTo(map)}base^=1}}
load()</script>"""


def serve():
    P = j2.placements(); live = json.loads((ROOT / "first-325/live-before-write-2026-12-07.json").read_text())
    ids = sheets(); cache = {}
    rep = {r["id"]: r for r in json.loads((D.OUT / "package-report.json").read_text())["rows"]}
    get = lambda: json.loads(OUT.read_text()) if OUT.exists() else {"marks": {}, "log": []}

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def send(self, b, k): self.send_response(200); self.send_header("Content-Type", k); self.end_headers(); self.wfile.write(b)
        def do_GET(self):
            u, _, q = self.path.partition("?")
            if u == "/": return self.send(PAGE.encode(), "text/html; charset=utf-8")
            if u == "/state":
                S = get(); todo = [s for s in ids if s not in S["marks"]]
                if not todo:
                    from collections import Counter
                    return self.send(json.dumps({"end": True, "counts": str(dict(Counter(S["marks"].values())))}).encode(), "application/json")
                sid = todo[0]
                if sid not in cache: cache[sid] = render(sid, P, live)
                return self.send(json.dumps(dict(sid=sid, name=P[sid]["name"], n=len(S["marks"]) + 1, of=len(ids),
                                                 move=rep[sid].get("move_centre_m"), **cache[sid][1])).encode(), "application/json")
            if u == "/img":
                sid = q.split("=")[1]
                if sid not in cache: cache[sid] = render(sid, P, live)
                return self.send(cache[sid][0], "image/png")
        def do_POST(self):
            a = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            with LOCK:
                S = get()
                if a["a"] == "undo" and S["log"]:
                    S["marks"].pop(S["log"].pop(), None)
                elif a["a"] in "yns" and a.get("sid"):
                    S["marks"][a["sid"]] = a["a"]; S["log"].append(a["sid"])
                OUT.write_text(json.dumps(S, indent=1))
            self.send(b"{}", "application/json")

    print("http://127.0.0.1:8827/", flush=True)
    ThreadingHTTPServer(("127.0.0.1", 8827), H).serve_forever()


if __name__ == "__main__":
    serve()
