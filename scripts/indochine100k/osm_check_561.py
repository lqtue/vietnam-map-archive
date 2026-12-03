"""Series 561: where do placed sheets sit on the ground? OSM features as the witness (docs/research/osm-check-561.md).

Run from the main checkout root:
  python3 <this> draw                                   -> work/indochine-100k/osm-check-561-draw.json (worktree, tracked)
  python3 <this> items                                  -> osm-check-561-items.json (Overpass: river confluences and
                                                           main-road junctions inside each drawn sheet)
  VMA_TILES_R2=1 work/ocr/.venv/bin/python <this> fetch -> work/indochine-100k/osm-check-561/crops/<i>.png (untracked)
  python3 <this> page [port]                            -> http://localhost:8798, answers to osm-check-561-answers.json
  python3 <this> score                                  -> osm-check-561-score.json

The placement scored is the live one: the four stored corners and their wgs84 values, fitted as an order-1 polynomial
(affine, least squares) in Web Mercator, as Allmaps does for these annotations.

The page shows, left, today's imagery (Esri, or OSM) with the OSM feature marked; right, a 600 px crop of the old sheet
around where the placement puts that feature, its centre moved by up to 150 px. Tuệ clicks the same feature on the
old sheet, or marks it gone (n) or can't tell (u). The page never shows the predicted position, the sheet or its name."""
import json, math, os, random, statistics, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve()
TRACKED = HERE.parents[2] / "work/indochine-100k"
ROUND = int(os.environ.get("OSM_ROUND", "1"))
SFX = "" if ROUND == 1 else f"-r{ROUND}"
DRAW, ITEMS = TRACKED / f"osm-check-561{SFX}-draw.json", TRACKED / f"osm-check-561{SFX}-items.json"
ANSWERS, SCORE = TRACKED / f"osm-check-561{SFX}-answers.json", TRACKED / f"osm-check-561{SFX}-score.json"
SHEETS = Path("work/indochine-100k")
CROPS = SHEETS / f"osm-check-561/crops{SFX}"
SEED, N_SHEETS, PER_SHEET, S, JIT = 20261207, 15, 4, 600, 150
if ROUND == 2:  # confirm a fixed shift on fresh sheets, town junctions only (osm-check-561.md, round 2)
    SEED, N_SHEETS, PER_SHEET = 20261208, 10, 3
# round-1 shift, frozen before round 2 (placement minus OSM, metres east and north)
SHIFT_E, SHIFT_N = -480.2, 30.0
EXCLUDE_NAMES = ("phu di", "ban khana", "kralanh")
CORNERS = ("NW", "NE", "SE", "SW")
R = 6378137.0


def merc(lon, lat):
    return R * math.radians(lon), R * math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))


def unmerc(x, y):
    return math.degrees(x / R), math.degrees(2 * math.atan(math.exp(y / R)) - math.pi / 2)


def fit(d):
    """Affine pixel -> mercator, and its inverse, from the four stored corners (least squares)."""
    P = np.array([[*d["corners"][c], 1] for c in CORNERS])
    G = np.array([merc(*d["wgs84"][c]) for c in CORNERS])
    A, *_ = np.linalg.lstsq(P, G, rcond=None)  # 3x2
    M = np.vstack([A.T, [0, 0, 1]])
    return M, np.linalg.inv(M)


def px_to_ll(d, x, y):
    M, _ = fit(d)
    gx, gy, _ = M @ [x, y, 1]
    return unmerc(gx, gy)


def ll_to_px(d, lon, lat):
    _, Mi = fit(d)
    x, y, _ = Mi @ [*merc(lon, lat), 1]
    return x, y


def draw():
    if DRAW.exists():
        sys.exit("draw exists")
    pool = []
    for f in sorted(SHEETS.glob("*-*-*-*-*.json")):
        d = json.loads(f.read_text())
        if not isinstance(d, dict) or "corners" not in d or d.get("verdict") or "wgs84" not in d:
            continue
        if any(k in (d.get("name") or "").casefold() for k in EXCLUDE_NAMES):
            continue
        lat = sum(d["wgs84"][c][1] for c in CORNERS) / 4
        pool.append((lat, f.stem))
    if ROUND == 2:
        used = set(json.loads((TRACKED / "osm-check-561-draw.json").read_text())["sheets"])
        pool = [p for p in pool if p[1] not in used]
    pool.sort()
    rng = random.Random(SEED)
    k = len(pool) / N_SHEETS
    bands = [pool[int(i * k):int((i + 1) * k)] for i in range(N_SHEETS)]
    pick = [rng.choice(b)[1] for b in bands]  # one per latitude band
    # a second sheet per band (added before any click: the first 15 gave only 38 items, two southern sheets none)
    pick = pick +  [rng.choice([x for x in b if x[1] not in pick])[1] for b in bands]
    if ROUND == 2:  # 3 more per band (added before any click: 2 per band gave only 14 town junctions)
        for _ in range(3):
            pick = pick + [rng.choice([x for x in b if x[1] not in pick])[1] for b in bands]
    DRAW.write_text(json.dumps({"seed": SEED, "pool": len(pool), "sheets": pick,
                                "sheet_json_sha256": {s: __import__("hashlib").sha256((SHEETS / f"{s}.json").read_bytes()).hexdigest() for s in pick}}, indent=1))
    print(len(pool), "placed sheets; drew", len(pick))


def overpass(q):
    import hashlib
    cache = SHEETS / "osm-check-561/overpass" / (hashlib.sha256(q.encode()).hexdigest()[:16] + ".json")
    if cache.exists():
        return json.loads(cache.read_text())
    js = _overpass(q)
    cache.parent.mkdir(parents=True, exist_ok=True); cache.write_text(json.dumps(js))
    return js


def _overpass(q):
    import socket, requests
    import urllib3.util.connection as uc
    uc.allowed_gai_family = lambda: socket.AF_INET
    urls = ("https://maps.mail.ru/osm/tools/overpass/api/interpreter", "https://overpass-api.de/api/interpreter")
    wait = 10
    for attempt in range(8):  # exponential backoff, as the server asks
        url = urls[attempt % len(urls)]
        try:
            r = requests.post(url, data={"data": q}, timeout=300, headers={"User-Agent": "vma-research-script/1.0"})
            if r.ok and r.text.lstrip().startswith("{"):
                return r.json()
            print("overpass", url, r.status_code, flush=True)
        except Exception as e:
            print("overpass", url, type(e).__name__, flush=True)
        time.sleep(wait); wait = min(wait * 2, 160)
    raise RuntimeError("overpass failed")


def shared_nodes(js, key):
    """Nodes shared by ways whose `key` names differ: a confluence or a junction, not a joint inside one road/river."""
    nodes = {e["id"]: (e["lon"], e["lat"]) for e in js["elements"] if e["type"] == "node"}
    by = {}
    for e in js["elements"]:
        if e["type"] != "way":
            continue
        t = e.get("tags", {})
        nm = t.get("name") or t.get("ref") or t.get("name:en")
        if not nm:
            continue
        for n in e["nodes"]:
            by.setdefault(n, set()).add(nm)
    return [(n, *nodes[n], sorted(v)) for n, v in by.items() if len(v) >= 2 and n in nodes]


def items():
    meta = json.loads(DRAW.read_text())
    rng = random.Random(SEED + 1)
    out = []
    for sid in meta["sheets"]:
        d = json.loads((SHEETS / f"{sid}.json").read_text())
        lons = [d["wgs84"][c][0] for c in CORNERS]; lats = [d["wgs84"][c][1] for c in CORNERS]
        ins = 0.03  # degrees, about 3 km in from the edge
        s, w, n, e = min(lats) + ins, min(lons) + ins, max(lats) - ins, max(lons) - ins
        bb = f"({s},{w},{n},{e})"
        if ROUND == 2:
            out += town_items(sid, d, bb, (s, w, n, e), rng)
            continue
        riv = overpass(f'[out:json][timeout:120];way["waterway"="river"]{bb};out body;>;out skel qt;')
        road = overpass(f'[out:json][timeout:120];way["highway"~"^(trunk|primary|secondary)$"]{bb};out body;>;out skel qt;')
        cand = [("confluence", *c) for c in shared_nodes(riv, "name")] + [("junction", *c) for c in shared_nodes(road, "name")]
        cand = [c for c in cand if s <= c[3] <= n and w <= c[2] <= e]
        rng.shuffle(cand)
        chosen = []
        for kind_pref in ("confluence", "junction", "confluence", "junction") + ("confluence", "junction") * 4:
            if len(chosen) >= PER_SHEET:
                break
            for c in cand:
                if c[0] != kind_pref or c in chosen:
                    continue
                if all(math.hypot((c[2] - o[2]) * 109000, (c[3] - o[3]) * 110000) > 5000 for o in chosen):
                    chosen.append(c); break
        for c in chosen:
            out.append({"sheet": sid, "kind": c[0], "osm_node": c[1], "lon": c[2], "lat": c[3], "names": c[4]})
        print(sid[:8], d.get("name"), "candidates", len(cand), "chosen", len(chosen), flush=True)
        time.sleep(2)
    rng.shuffle(out)
    for i, o in enumerate(out):
        d = json.loads((SHEETS / f"{o['sheet']}.json").read_text())
        # centred on the live (uncorrected) prediction in both rounds, so any pull toward the crop centre works
        # against the correction, not for it
        x, y = ll_to_px(d, o["lon"], o["lat"])
        o["i"] = i
        o["x0"] = round(x) - S // 2 + rng.randint(-JIT, JIT)
        o["y0"] = round(y) - S // 2 + rng.randint(-JIT, JIT)
    ITEMS.write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(len(out), "items ->", ITEMS)


def town_items(sid, d, bb, box, rng):
    """Round 2: road junctions (two differently named or numbered roads, tertiary and up) within 1.5 km of a town."""
    s, w, n, e = box
    js = overpass(f'[out:json][timeout:120];(node["place"~"^(city|town)$"]{bb};way["highway"~"^(trunk|primary|secondary|tertiary)$"]{bb};);out body;>;out skel qt;')
    towns = [(el["lon"], el["lat"]) for el in js["elements"] if el["type"] == "node" and el.get("tags", {}).get("place") in ("city", "town")]
    near = lambda c: any(math.hypot((c[1] - t[0]) * 109000, (c[2] - t[1]) * 110000) <= 1500 for t in towns)
    cand = [c for c in shared_nodes(js, "name") if s <= c[2] <= n and w <= c[1] <= e and near(c)]
    rng.shuffle(cand)
    chosen = []
    for c in cand:
        if len(chosen) >= PER_SHEET:
            break
        if all(math.hypot((c[1] - o[1]) * 109000, (c[2] - o[2]) * 110000) > 3000 for o in chosen):
            chosen.append(c)
    print(sid[:8], d.get("name"), "towns", len(towns), "candidates", len(cand), "chosen", len(chosen), flush=True)
    return [{"sheet": sid, "kind": "junction", "osm_node": c[0], "lon": c[1], "lat": c[2], "names": c[3]} for c in chosen]


def fetch():
    sys.path.insert(0, str(HERE.parents[2] / "work/ocr/scripts"))
    import socket
    import urllib3.util.connection as c
    c.allowed_gai_family = lambda: socket.AF_INET
    if not os.environ.get("VMA_TILES_R2"):
        sys.exit("set VMA_TILES_R2=1")
    import iiif_tiles as T
    CROPS.mkdir(parents=True, exist_ok=True)
    bad = []
    for o in json.loads(ITEMS.read_text()):
        p = CROPS / f"{o['i']}.png"
        if p.exists():
            continue
        info = T.get_image_info("https://iiif.maparchive.vn/iiif/" + o["sheet"])
        x0 = min(max(0, o["x0"]), info["width"] - S); y0 = min(max(0, o["y0"]), info["height"] - S)
        if (x0, y0) != (o["x0"], o["y0"]):
            bad.append((o["i"], "clamped")); continue
        st = {}
        im = T.fetch_crop_level0("https://iiif.maparchive.vn/iiif/" + o["sheet"], x0, y0, S, S, S, stats=st, max_workers=6)
        if st.get("coverage", 0) < 1:
            bad.append((o["i"], "coverage")); continue
        im.convert("RGB").save(p)
    print(len(list(CROPS.glob("*.png"))), "saved;", bad)


PAGE = r"""<!doctype html><html><head><meta charset="utf-8"><title>Old sheet vs today</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"><script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<style>body{font:15px system-ui;margin:12px;background:#f4f4f0}#row{display:flex;gap:12px;align-items:flex-start}
#map{width:600px;height:600px;border:1px solid #999}#wrap{position:relative;border:1px solid #999;cursor:crosshair}
#img{display:block;width:600px;height:600px}.mk{position:absolute;background:red;pointer-events:none}
.k{font:12px ui-monospace,monospace;background:#ddd;padding:1px 5px;border-radius:3px}#kind{font-weight:bold;font-size:18px}</style></head><body>
<div><b id="pos"></b> &nbsp;<span id="kind"></span> &nbsp;<span id="done"></span> &nbsp;<span id="msg" style="color:#a00"></span></div>
<p style="margin:6px 0">Left: today, the red cross is the feature. Right: the old sheet. <b>Click the same feature on the old sheet</b>,
then <span class="k">Enter</span>. <span class="k">n</span> gone or changed · <span class="k">u</span> can't tell ·
<span class="k">←</span><span class="k">→</span> move · <span class="k">s</span> switch imagery / OSM</p>
<div id="row"><div id="map"></div><div id="wrap"><img id="img" draggable="false"><div class="mk" id="v" style="width:1px;height:21px;display:none"></div><div class="mk" id="h" style="height:1px;width:21px;display:none"></div></div></div>
<script>
let S=[],k=0,t0=0,pt=null,sat=true;const $=id=>document.getElementById(id);
const map=L.map('map',{zoomControl:true});
const esri=L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',{maxZoom:19});
const osm=L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19,attribution:'© OpenStreetMap'});
esri.addTo(map);let cross=null;
async function load(){S=await (await fetch('/state')).json();k=S.findIndex(o=>!o.status);if(k<0)k=0;show();}
function mark(){const v=$('v'),h=$('h');if(!pt){v.style.display=h.style.display='none';return;}v.style.display=h.style.display='block';
v.style.left=pt[0]+'px';v.style.top=(pt[1]-10)+'px';h.style.left=(pt[0]-10)+'px';h.style.top=pt[1]+'px';}
function show(){const o=S[k];$('img').src='/img/'+o.i;$('pos').textContent=(k+1)+' / '+S.length;$('kind').textContent=o.kind=='confluence'?'RIVER CONFLUENCE':'ROAD JUNCTION';
$('done').textContent=S.filter(o=>o.status).length+' answered'+(o.status?' · saved':'');$('msg').textContent='';pt=null;mark();
map.setView([o.lat,o.lon],15);if(cross)map.removeLayer(cross);
cross=L.layerGroup([L.polyline([[o.lat,o.lon-0.0012],[o.lat,o.lon+0.0012]],{color:'red',weight:2}),L.polyline([[o.lat-0.0012,o.lon],[o.lat+0.0012,o.lon]],{color:'red',weight:2})]).addTo(map);t0=performance.now();}
$('img').addEventListener('click',e=>{const r=$('img').getBoundingClientRect();pt=[e.clientX-r.left,e.clientY-r.top];mark();});
async function save(status){const o=S[k];if(status=='click'&&!pt){$('msg').textContent='click the feature on the old sheet first';return;}
await fetch('/answer',{method:'POST',body:JSON.stringify({i:o.i,status,x:pt?pt[0]:null,y:pt?pt[1]:null,secs:(performance.now()-t0)/1000})});o.status=status;if(k<S.length-1)k++;show();}
document.addEventListener('keydown',e=>{if(e.key=='Enter')save('click');else if(e.key=='n')save('gone');else if(e.key=='u')save('unsure');
else if(e.key=='s'){if(sat){map.removeLayer(esri);osm.addTo(map);}else{map.removeLayer(osm);esri.addTo(map);}sat=!sat;}
else if(e.key=='ArrowRight'&&k<S.length-1){k++;show();}else if(e.key=='ArrowLeft'&&k>0){k--;show();}});
load();</script></body></html>"""


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, body, ctype):
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Cache-Control", "no-store")
        self.end_headers(); self.wfile.write(body)

    def do_GET(self):
        it = json.loads(ITEMS.read_text())
        ans = json.loads(ANSWERS.read_text()) if ANSWERS.exists() else {}
        if self.path == "/":
            return self.send(200, PAGE.encode(), "text/html; charset=utf-8")
        if self.path == "/state":  # the OSM point and kind only; never the sheet, the window origin or the prediction
            return self.send(200, json.dumps([{"i": o["i"], "kind": o["kind"], "lon": o["lon"], "lat": o["lat"],
                                               "status": (ans.get(str(o["i"])) or {}).get("status")} for o in it]).encode(), "application/json")
        if self.path.startswith("/img/"):
            p = CROPS / f"{int(self.path[5:])}.png"
            return self.send(200, p.read_bytes(), "image/png") if p.exists() else self.send(404, b"", "text/plain")
        self.send(404, b"", "text/plain")

    def do_POST(self):
        b = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if b["status"] not in ("click", "gone", "unsure"):
            return self.send(400, b"", "text/plain")
        ans = json.loads(ANSWERS.read_text()) if ANSWERS.exists() else {}
        ans[str(int(b["i"]))] = {"status": b["status"], "x": b["x"], "y": b["y"], "secs": round(float(b["secs"]), 1),
                                 "at": time.strftime("%Y-%m-%dT%H:%M:%S")}
        tmp = ANSWERS.with_suffix(".tmp"); tmp.write_text(json.dumps(ans, indent=1)); os.replace(tmp, ANSWERS)
        self.send(200, b"{}", "application/json")


def score():
    it = json.loads(ITEMS.read_text()); ans = json.loads(ANSWERS.read_text())
    rows = []
    for o in it:
        a = ans.get(str(o["i"]))
        if not a or a["status"] != "click":
            continue
        d = json.loads((SHEETS / f"{o['sheet']}.json").read_text())
        lon, lat = px_to_ll(d, o["x0"] + a["x"], o["y0"] + a["y"])  # where the placement puts the old feature
        de = (lon - o["lon"]) * 111320 * math.cos(math.radians(o["lat"]))
        dn = (lat - o["lat"]) * 110574
        rows.append({"i": o["i"], "sheet": o["sheet"], "kind": o["kind"], "lat": o["lat"], "de": de, "dn": dn})
    n_all = len(it); st = {s: sum(1 for a in ans.values() if a["status"] == s) for s in ("click", "gone", "unsure")}
    me, mn = statistics.median(r["de"] for r in rows), statistics.median(r["dn"] for r in rows)
    mag = math.hypot(me, mn)
    ang = lambda r: math.degrees(math.atan2(r["dn"], r["de"]))
    a0 = math.degrees(math.atan2(mn, me))
    within = sum(1 for r in rows if abs((ang(r) - a0 + 180) % 360 - 180) <= 45) / len(rows)
    raw = sorted(math.hypot(r["de"], r["dn"]) for r in rows)
    res = sorted(math.hypot(r["de"] - me, r["dn"] - mn) for r in rows)
    q = lambda v, p: v[min(len(v) - 1, int(p * len(v)))]
    out = {"items": n_all, "answers": st, "scored": len(rows),
           "shift_m": {"east": round(me, 1), "north": round(mn, 1), "size": round(mag, 1), "share_within_45deg": round(within, 3)},
           "raw_m": {"median": round(statistics.median(raw), 1), "p90": round(q(raw, .9), 1), "max": round(max(raw), 1)},
           "after_shift_m": {"median": round(statistics.median(res), 1), "p90": round(q(res, .9), 1), "max": round(max(res), 1)},
           "datum_shift_found": mag > 50 and within >= 0.7, "good_to_50m_after_shift": q(res, .9) <= 50,
           "rows": rows}
    if ROUND == 2:  # the round-1 shift, applied unchanged
        ce = [r["de"] - SHIFT_E for r in rows]; cn = [r["dn"] - SHIFT_N for r in rows]
        cor = sorted(math.hypot(x, y) for x, y in zip(ce, cn))
        out["corrected_m"] = {"median_east": round(statistics.median(ce), 1), "median_north": round(statistics.median(cn), 1),
                              "median": round(statistics.median(cor), 1), "p90": round(q(cor, .9), 1), "max": round(max(cor), 1)}
        out["share_west"] = round(sum(r["de"] < 0 for r in rows) / len(rows), 3)
        out["shift_confirmed"] = (len(rows) >= 15 and abs(statistics.median(ce)) <= 150 and abs(statistics.median(cn)) <= 150
                                  and statistics.median(cor) < statistics.median(raw))
    SCORE.write_text(json.dumps(out, indent=1)); print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=1))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "page":
        port = int(sys.argv[2]) if len(sys.argv) > 2 else 8798
        print(f"http://localhost:{port}"); ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
    else:
        {"draw": draw, "items": items, "fetch": fetch, "score": score}[cmd]()
