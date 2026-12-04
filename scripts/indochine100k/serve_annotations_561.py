"""Serve series-561 georeference annotations from this machine so the Allmaps viewer can show a whole sheet
(mask, placement) WITHOUT pushing anything to Allmaps or production.
  live      = the stored corners of the sheet file (what our pipeline holds)
  corrected = the option-C dry-run copy (work/indochine-100k/correction-561-c/)
  terrain   = the correction-D dry-run copy (correction_561_d.py): differs from C only on the terrain outliers
  both      = one annotation page with the two, the corrected one on top
Run from the main checkout root:  python3 <worktree>/scripts/indochine100k/serve_annotations_561.py [--port 8797]
Open http://127.0.0.1:8797/ and pick a sheet, or http://127.0.0.1:8797/approve for the approve page
(risk-ordered; keys o = ok, f = flag, n = needs hand placement, arrows = next/previous; saved to
work/indochine-100k/approve-561-marks.json in the main checkout).
http://127.0.0.1:8797/measure is the page for measuring the picked sheets (one job, no buttons).
Key p = measure: click a feature on the old sheet, then the same feature on the satellite. Pairs are saved to
work/indochine-100k/approve-561-points.json as "how far the sheet must move from the LIVE placement" (east_m, north_m),
with the scan pixel, so they survive a re-placement. While measuring, the sheet is shown in its LIVE placement and the
terrain, shared-shift and median figures stay hidden until the sheet has 3 pairs. The reader sees the placement, so these are correction points,
NOT a blind accuracy test.
View "from neighbour": a sheet with no points and no mark opens moved like the sheet(s) beside it that have 3+ points or
that you marked ok. Pressing o records that move (move_m, from, steps = how many sheets away from your points) and jumps
to the next sheet beside it. This is an eyeball confirmation of a borrowed shift, not a measurement, and it cannot show a
stretch inside a sheet. A sheet whose own terrain fit differs from the borrowed move by more than 250 m (east or north)
does not borrow by default: it opens in its own placement with a warning. Borrowing stops 2 sheets from your points. Binds to 127.0.0.1 only. The viewer page (viewer.allmaps.org) fetches
the annotation from your browser, and the scan tiles from iiif.maparchive.vn (one sheet at a time, interactive).
Safari blocks https pages from reading http://127.0.0.1: use Chrome or Firefox."""
import csv, html, json, math, os, re, sys, socket
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote
HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1] / "lib")); sys.path.insert(0, str(HERE.parents[2] / "work/core"))
import georef_annotation as G
import urllib3.util.connection as _c; _c.allowed_gai_family = lambda: socket.AF_INET
from vma_core import iiif as T
PORT = int(sys.argv[sys.argv.index("--port") + 1]) if "--port" in sys.argv else 8797
D = Path("work/indochine-100k"); CORNERS = ("NW", "NE", "SE", "SW")
sheets = {}
for f in sorted(D.glob("*-*-*-*-*.json")):
    d = json.loads(f.read_text())
    if isinstance(d, dict) and "wgs84" in d and "corners" in d and (D / "correction-561-c" / f.name).exists():
        sheets[f.stem] = d
sizes = {}
import time, threading, importlib.util, io
import numpy as np
from PIL import Image, ImageDraw
_spec = importlib.util.spec_from_file_location("osm", HERE.parent / "osm_check_561.py"); osm = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(osm)
CACHE = D / "approve-cache"; CACHE.mkdir(exist_ok=True); LOCK = threading.Lock(); OVW = 1400
DIRS = {"corr": "correction-561-c", "terr": "correction-561-d"}
TABLE = HERE.parents[2] / "work/indochine-100k/correction-561-d-table.csv"
OUTLIER = {r["sheet"]: r for r in csv.DictReader(TABLE.open()) if r["kind"] == "terrain outlier"}
def placement(sid, which):
    return sheets[sid] if which == "live" else json.loads((D / DIRS[which] / f"{sid}.json").read_text())
SHARP = 3500
def overview(sid, width=OVW):
    """The whole sheet at about `width` px, from the R2 tile pyramid (cached on disk)."""
    f = CACHE / (f"{sid}.jpg" if width == OVW else f"{sid}.sharp.jpg")
    if not f.exists():
        base = f"https://iiif.maparchive.vn/iiif/{sid}"; info = T.get_image_info(base); sizes[sid] = (info["width"], info["height"])
        size = width if width == OVW else info["width"] // 2     # sharp = half scan size (about 170 tiles), never full size
        im = T.fetch_crop_level0(base, 0, 0, info["width"], info["height"], size, max_workers=6).convert("RGB"); im.save(f, quality=88)
        (CACHE / f"{sid}.size").write_text(f"{info['width']} {info['height']}")
    w, h = map(int, (CACHE / f"{sid}.size").read_text().split()); sizes[sid] = (w, h)
    return Image.open(f), w, h
def warped(sid, which, width=OVW):
    """PNG warped to Web-Mercator-aligned axes, transparent outside the rim quad, and its lat/lon bounds."""
    d = placement(sid, which); out = CACHE / (f"{sid}.{which}.webp" if width == OVW else f"{sid}.{which}.sharp.webp")
    with LOCK:
        im, w, h = overview(sid, width); k = im.width / w
        M, Mi = osm.fit(d)
        mx = [osm.merc(*d["wgs84"][c]) for c in CORNERS]
        x0, x1 = min(a for a, b in mx), max(a for a, b in mx); y0, y1 = min(b for a, b in mx), max(b for a, b in mx)
        ow = width; oh = max(2, round(ow * (y1 - y0) / (x1 - x0))); sx = (x1 - x0) / ow; sy = (y1 - y0) / oh
        # output (u,v) -> mercator (x0+u*sx, y1-v*sy) -> source px (Mi) -> overview px (k)
        A = Mi[:2] * k; a, b, c = A[0][0] * sx, -A[0][1] * sy, A[0][0] * x0 + A[0][1] * y1 + A[0][2] * 1
        dd, e, f = A[1][0] * sx, -A[1][1] * sy, A[1][0] * x0 + A[1][1] * y1 + A[1][2] * 1
        if not out.exists():
            rgb = im.transform((ow, oh), Image.AFFINE, (a, b, c, dd, e, f), resample=Image.BILINEAR)
            mask = Image.new("L", (ow, oh), 0)
            ImageDraw.Draw(mask).polygon([((m[0] - x0) / sx, (y1 - m[1]) / sy) for m in mx], fill=255)
            rgb.putalpha(mask); rgb.save(out, "WEBP", quality=85)
        sw, ne = osm.unmerc(x0, y0), osm.unmerc(x1, y1)
        return out, {"bounds": [[sw[1], sw[0]], [ne[1], ne[0]]], "corners": [[d["wgs84"][c][1], d["wgs84"][c][0]] for c in CORNERS]}
STATE = Path(os.environ.get("APPROVE_STATE", D))          # set it to try the page without touching your marks
MARKS = STATE / "approve-561-marks.json"
POINTS = STATE / "approve-561-points.json"
def box(d):
    lo, la = zip(*(d["wgs84"][c] for c in CORNERS))
    return min(lo), max(lo), min(la), max(la)
def beside(a, b):      # the two sheets share an edge (same test as neighbour_test_561.py)
    x0, x1, y0, y1 = box(a); u0, u1, v0, v1 = box(b); ox, oy = min(x1, u1) - max(x0, u0), min(y1, v1) - max(y0, v0)
    return (abs(ox) < 0.03 and oy > 0.5 * min(y1 - y0, v1 - v0)) or (abs(oy) < 0.03 and ox > 0.5 * min(x1 - x0, u1 - u0))
FIT = {r["sheet"]: [r["east_m"], r["north_m"]] for r in json.loads((HERE.parents[2] / "work/indochine-100k/terrain-pool-read-561.json").read_text())["rows"] if r["accepted"]}
def points():
    return json.loads(POINTS.read_text()) if POINTS.exists() else {}
KNOWN_BAD = ("Phu Diên Châu (W)", "Ban Khana (W)", "Kralanh (W)")
PICK = json.loads((HERE.parents[2] / "work/indochine-100k/anchor-pick-561.json").read_text())
def anchors():
    """One sheet per area; if it was marked flag/place since the pick and has under 3 points, the next one in that area."""
    m, P = marks(), points()
    def unusable(i):
        k = m.get(i)
        return bool(k) and k["mark"] != "ok" and k["t"] > PICK["picked_at"][:19] and len(P.get(i, {}).get("pairs", [])) < 3
    return [next((s["id"] for s in area if not unusable(s["id"])), area[0]["id"]) for area in PICK["areas"]]
def order():
    """Risk order: unplaced, flagged (verdict), known faults, then the rest by a geometry proxy (scale_gap + aspect_err, high first).
    The proxy is NOT the label-confirmed / unconfirmed split of the preprint."""
    out = []
    for f in sorted(D.glob("*-*-*-*-*.json")):
        d = json.loads(f.read_text())
        if not isinstance(d, dict): continue
        sid = f.stem; placed = sid in sheets; o = OUTLIER.get(sid); note = "; ".join(d.get("verdict") or [])[:80]
        if o:
            bad = "DISAGREE" in o["click_check"]
            g, r = "0 terrain outlier", (-1e6 if bad else 0) - max(int(o["move_diff_m"] or 0), int(o["half_gap_m"]))
            note = (f"terrain moves {o['east_m']} E / {o['north_m']} N m; halves of this sheet differ {o['half_gap_m']} m"
                    + (f"; edge to other half {o['edge_east_live_m']} -> {o['edge_east_after_m']} m (+ gap, - overlap)" if o["move_diff_m"] else "") + ("; CLICKS DISAGREE" if bad else ""))
        elif not placed: g, r = "1 unplaced", 0
        elif d["name"] in KNOWN_BAD: g, r = "2 known fault", 0
        elif d.get("verdict"): g, r = "3 flagged", 0
        else: g, r = "4 rest (proxy order)", -(d.get("scale_gap") or 0) - (d.get("aspect_err") or 0)
        out.append({"id": sid, "name": d.get("name"), "group": g, "placed": placed, "note": note, "outlier": bool(o), "_r": r})
    # put each outlier's other half straight after it, so the pair is judged together
    half = lambda n: re.sub(r" \([WE]\)$", "", n or "").replace("-", " ")
    lead = {}
    for x in sorted((x for x in out if x["outlier"]), key=lambda x: x["_r"]): lead.setdefault(half(x["name"]), x["_r"])
    for x in out:
        x["_s"] = 0
        k = half(x["name"])
        if k in lead and re.search(r" \([WE]\)$", x["name"] or ""):
            if not x["outlier"]: x["group"], x["note"], x["_s"] = "0 terrain outlier", "other half of an outlier", 1
            x["_r"] = lead[k]
    A = anchors()                                   # flat sheets to measure by hand come first
    AS = json.loads((HERE.parents[2] / "work/indochine-100k/aside-561.json").read_text()); aside = [r["sheet"] for r in AS["click"]]
    for x in out:
        x["aside"] = aside.index(x["id"]) if x["id"] in aside else None       # second hand round: the measure page
        if x["aside"] is not None:       # stored ground size per pixel over the scan's own: under 1 = drawn squeezed
            x["stretch"] = [a / b for a, b in zip(json.loads((D / f"{x['id']}.json").read_text())["m_per_px"], AS["scan_m_per_px"])]
        x["anchor"] = x["id"] in A
        if x["anchor"]:
            i = A.index(x["id"]); x["group"], x["_r"], x["_s"], x["note"] = f"0 MEASURE {i + 1:02d} of {len(A)}: press p, 4 points, top and bottom", i, 0, ""
    out.sort(key=lambda x: (x["group"], x["_r"], half(x["name"]), x["_s"], x["name"] or ""))
    for x in out: x.pop("_r"); x.pop("_s")
    for x in out:
        if x["placed"]:
            lon, lat = sheets[x["id"]]["wgs84"]["NW"]; x["nw"] = [lat, lon]; x["terrain"] = FIT.get(x["id"])
            x["nb"] = [t for t in sheets if t != x["id"] and beside(sheets[x["id"]], sheets[t])]
    return out
def marks():
    return json.loads(MARKS.read_text()) if MARKS.exists() else {}
APPROVE = r"""<!doctype html><meta charset=utf-8><title>Approve 561</title>
<link rel=stylesheet href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"><script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<style>body{margin:0;font:14px system-ui;display:flex;flex-direction:column;height:100vh}
#bar{padding:6px 10px;background:#f4f1ea;display:flex;gap:8px;align-items:center;flex-wrap:wrap}
button{font:14px system-ui;padding:5px 10px;cursor:pointer}.ok{background:#b8e6b8}.fl{background:#f5b5b5}.np{background:#f5dd9a}
#map{flex:1}#note{width:200px}#list{max-height:30vh;overflow:auto;font-size:12px;background:#fff;border-bottom:1px solid #ccc;display:none}
#list div{padding:2px 8px;cursor:pointer}#list div.cur{background:#dde}#msg{position:absolute;z-index:999;left:50%;top:50%;transform:translate(-50%,-50%);background:#fffc;padding:20px;font-size:18px;display:none}
.sheet-img{transition:none}
#pts{position:absolute;z-index:999;right:10px;top:10px;background:#fffe;padding:8px 10px;font:12px ui-monospace,monospace;display:none;max-height:70%;overflow:auto;white-space:pre}</style>
<div id=bar><b id=nm></b> <span id=grp></span> <span id=st></span>
<button onclick="go(-1)">&larr;</button><button onclick="go(1)">&rarr;</button>
<button class=ok onclick="mark('ok')">ok (o)</button><button class=fl onclick="mark('flag')">flag (f)</button><button class=np onclick="mark('place')">needs hand placement (n)</button>
<input id=note placeholder="note">
<button onclick="cycle()">placement: <b id=wl></b> (c)</button>
<button id=mb onclick="measure()">measure (p)</button>
<button onclick="bm(1)">basemap: <b id=bl>satellite</b> (s)</button>
<label><input type=checkbox id=mul checked onchange="blend()"> see-through paper (m)</label>
opacity <input type=range id=op min=0 max=100 value=80 oninput="blend()" style="width:90px">
<button onclick="list.style.display=list.style.display=='block'?'none':'block'">list</button> <span id=prog></span></div>
<div id=list></div><div style="position:relative;flex:1;display:flex"><div id=map></div><div id=msg></div><div id=pts></div></div>
<script>
const $=id=>document.getElementById(id),list=$('list');
let LST=[],MK={},PT={},ix=0,W2='corr',B=0,ME=false,HALF=null,VS=[0,0];
const LL=window.L;const m=LL.map('map',{zoomSnap:0.25}).setView([16,106],6);
const bases=[['satellite',LL.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',{maxZoom:18,attribution:'Esri World Imagery'})],
 ['OSM',LL.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19,attribution:'&copy; OpenStreetMap'})]];
bases[0][1].addTo(m);const grp=LL.layerGroup().addTo(m),pg=LL.layerGroup().addTo(m);let io=null;
function bm(){bases[B][1].remove();B=1-B;bases[B][1].addTo(m);bases[B][1].bringToBack();$('bl').textContent=bases[B][0]}
function blend(){if(io){io.setOpacity($('op').value/100);io.getElement().style.mixBlendMode=$('mul').checked?'multiply':'normal'}}
let busy=0;
async function draw(){grp.clearLayers();io=null;LOADED=null;HALF=null;const x=LST[ix];$('msg').style.display='none';$('wl').textContent=NM[W2];drawPts();
 if(!x.placed){$('msg').innerHTML='<b>No placement for this sheet.</b><br>Press <b>n</b> or the right arrow.';$('msg').style.display='block';return}
 const my=++busy;$('msg').textContent='loading the sheet (first time takes a few seconds)…';$('msg').style.display='block';
 const V=SHIFTED.includes(W2)?'live':W2,Q=ME?'?sharp':'';
 const r=await fetch('/ov/'+V+'/'+x.id+'.json'+Q);if(my!=busy)return;if(!r.ok){$('msg').textContent='could not load: '+(await r.text());return}
 const j=await r.json();if(my!=busy)return;$('msg').style.display='none';
 VS=[j.corners[0][0]-x.nw[0],j.corners[0][1]-x.nw[1]];
 if(SHIFTED.includes(W2)){const s=moveFor(W2,x);VS=[s[1]/110574,s[0]/(111320*Math.cos(x.nw[0]*Math.PI/180))];
  const mv=c=>[c[0]+VS[0],c[1]+VS[1]];j.bounds=j.bounds.map(mv);j.corners=j.corners.map(mv)}
 LOADED=x.id;io=LL.imageOverlay('/ov/'+V+'/'+x.id+'.webp'+Q,j.bounds,{opacity:$('op').value/100,className:'sheet-img'}).addTo(grp);
 io.on('load',blend);LL.polygon(j.corners,{color:COL[W2],weight:2,fill:false,interactive:false}).addTo(grp);
 j.corners.forEach(c=>LL.circleMarker(c,{radius:4,interactive:false,color:'#000',weight:1,fillColor:COL[W2],fillOpacity:1}).addTo(grp));
 if(!x.fit){m.fitBounds(j.bounds);x.fit=1}}
function setw(w){W2=w;draw()}
const NM={terr:'terrain',corr:'shared (option C)',live:'live',mine:'your points',nb:'from neighbour',kept:'the one you ok\'d'},
 COL={terr:'#1565d8',corr:'#18a028',live:'#d81e1e',mine:'#e69500',nb:'#8e24aa',kept:'#000'},SHIFTED=['mine','nb','kept'];
let LOADED=null,HIST=[],BYID={};
const MAXSTEPS=2;      // a sheet this many steps from your points lends no further
// a sheet can lend its position if it has 3+ points, or you marked it ok with a shifted placement showing
function source(id){const P=((PT[id]||{}).pairs||[]).filter(p=>p.view=='live'),k=MK[id];
 if(P.length>=3){const s=med(P);return {id,move:s,pts:true,steps:0,far:Math.round(Math.max(...P.map(p=>Math.hypot(p.east_m-s[0],p.north_m-s[1]))))}}
 if(k&&k.mark=='ok'&&k.view!='live'&&k.move_m&&(k.steps||0)<MAXSTEPS)return {id,move:k.move_m,pts:false,steps:k.steps||0,far:k.far||0};
 return null}
function nbMove(x){const S=(x.nb||[]).map(source).filter(Boolean);if(!S.length)return null;
 const P=S.filter(s=>s.pts),U=P.length?P:S;       // sheets you measured beat sheets you only ok'd
 const mv=[mid(U.map(s=>s.move[0])),mid(U.map(s=>s.move[1]))],t=x.terrain;
 return {move:mv,from:U.map(s=>BYID[s.id].name),steps:1+Math.min(...U.map(s=>s.steps)),far:Math.max(0,...U.map(s=>s.far||0)),
  clash:!!t&&Math.max(Math.abs(t[0]-mv[0]),Math.abs(t[1]-mv[1]))>250,agree:!!t&&Math.max(Math.abs(t[0]-mv[0]),Math.abs(t[1]-mv[1]))<=250}}
const moveFor=(w,x)=>w=='mine'?med(pairs()):w=='kept'?MK[x.id].move_m:nbMove(x).move;
const kept=x=>MK[x.id]&&MK[x.id].mark=='ok'&&MK[x.id].move_m;
const todo=x=>x.anchor&&((PT[x.id]||{}).pairs||[]).length<3;      // to measure: shown live, no answer, no borrowing
const waiting=x=>x.placed&&!x.anchor&&!MK[x.id]&&!((PT[x.id]||{}).pairs||[]).length&&nbMove(x)!=null&&!nbMove(x).clash;
function first(x){if(ME||(x.placed&&todo(x)))return 'live';if(!x.placed)return 'corr';if(kept(x))return 'kept';
 if(((PT[x.id]||{}).pairs||[]).length>=3)return 'mine';if(waiting(x))return 'nb';return x.outlier?'terr':'corr'}
const pairs=()=>(PT[LST[ix].id]||{}).pairs||[];
const mid=a=>{a=[...a].sort((p,q)=>p-q);const k=a.length>>1;return a.length%2?a[k]:(a[k-1]+a[k])/2};
const med=P=>[mid(P.map(p=>p.east_m)),mid(P.map(p=>p.north_m))];
const fmt=(e,n)=>`${Math.abs(Math.round(e))} m ${e<0?'W':'E'}, ${Math.abs(Math.round(n))} m ${n<0?'S':'N'}`;
function drawPts(){pg.clearLayers();const x=LST[ix],P=x.placed?pairs():[];$('mb').className=ME?'np':'';
 $('pts').style.display=ME||P.length?'block':'none';const hide=ME&&P.length<3;
 $('grp').textContent=x.group.slice(2)+(x.note&&!hide?' — '+x.note:'');if(!x.placed)return;
 const n=!ME&&!MK[x.id]&&!P.length&&!x.anchor?nbMove(x):null;
 if(n&&n.clash)$('grp').textContent=`CHECK: neighbour ${n.from.join(', ')} says ${fmt(...n.move)}, but this sheet's own terrain says ${fmt(...x.terrain)} (c to compare)`;
 else if(W2=='nb'&&!ME){const q=nbMove(x);if(q)$('grp').textContent=`from neighbour: ${fmt(...q.move)} — as ${q.from.join(', ')}`+
  (q.steps>1?` (${q.steps} sheets from your points)`:'')+(q.far>150?` (the points it comes from disagree by up to ${q.far} m)`:'')+(q.agree?' — its own terrain agrees':' — no terrain check')}
 for(const [k,p] of P.entries()){const a=p.old_live,b=p.modern;
  LL.polyline([a,b],{color:'#ffd400',weight:2,interactive:false}).addTo(pg);
  LL.circleMarker(a,{radius:5,color:'#d81e1e',fill:false,interactive:false}).bindTooltip(String(k+1),{permanent:true}).addTo(pg);
  LL.circleMarker(b,{radius:5,color:'#00c8ff',fill:false,interactive:false}).addTo(pg)}
 let t=ME?(HALF?'now click the SAME feature on the SATELLITE (Esc cancels)':'click a feature on the OLD SHEET'):'';
 t+='\nmove the sheet needs (from live):';P.forEach((p,k)=>t+=`\n ${k+1}. ${fmt(p.east_m,p.north_m)}`);
 if(P.length&&!hide){const s=med(P);t+=`\nyour median: ${fmt(...s)}`;
  if(P.length>1)t+=`\nfarthest point from median: ${Math.round(Math.max(...P.map(p=>Math.hypot(p.east_m-s[0],p.north_m-s[1]))))} m`}
 if(hide)t+=`\n\n${3-P.length} more before the comparison shows`;
 else{t+=`\nshared shift: about ${fmt(480,-26)}`;if(x.terrain)t+=`\nterrain:      ${fmt(...x.terrain)}`}
 t+='\n\np measure on/off · u undo last · Esc drop half pair';$('pts').textContent=t}
function measure(){ME=!ME;if(!ME)HALF=null;W2=first(LST[ix]);$('map').style.cursor=ME?'crosshair':'';m.doubleClickZoom[ME?'disable':'enable']();draw()}
function savePts(){const x=LST[ix];return fetch('/api/points',{method:'POST',body:JSON.stringify({id:x.id,name:x.name,pairs:pairs()})})}
function peek(on){if(io)io.setOpacity(on?0.08:$('op').value/100)}
m.on('click',e=>{if(!ME||!io)return;const x=LST[ix],c=[e.latlng.lat,e.latlng.lng];
 if(!HALF){HALF={old_live:[c[0]-VS[0],c[1]-VS[1]],view:W2};drawPts();LL.circleMarker(c,{radius:5,color:'#d81e1e',interactive:false}).addTo(pg);peek(true);return}
 const a=HALF.old_live,P=PT[x.id]||(PT[x.id]={name:x.name,pairs:[]});
 P.pairs.push({...HALF,modern:c,east_m:Math.round((c[1]-a[1])*111320*Math.cos(a[0]*Math.PI/180)),north_m:Math.round((c[0]-a[0])*110574),t:new Date().toISOString()});
 HALF=null;peek(false);savePts();if(W2=='mine')draw();else drawPts()});
function undo(){const x=LST[ix];if(HALF){HALF=null;peek(false)}else if(pairs().length){PT[x.id].pairs.pop();savePts()}
 if(W2=='mine'&&!pairs().length)setw(first(LST[ix]));else if(W2=='mine')draw();else drawPts()}
function cycle(){if(ME||todo(LST[ix]))return;const x=LST[ix],o=x.outlier?['terr','corr','live']:['corr','live'];if(!x.placed)return;
 if(nbMove(x))o.unshift('nb');if(pairs().length)o.unshift('mine');if(kept(x))o.unshift('kept');setw(o[(o.indexOf(W2)+1)%o.length])}
function lst(){list.innerHTML=LST.map((x,k)=>`<div class="${k==ix?'cur':''}" onclick="ix=${k};show()">${k+1}. ${x.name} <i>${x.group.slice(2)}</i> ${MK[x.id]?'['+MK[x.id].mark+']':''}</div>`).join('')}
function show(){const x=LST[ix];$('nm').textContent=(ix+1)+'/'+LST.length+'  '+x.name;$('grp').textContent=x.group.slice(2)+(x.note?' — '+x.note:'');
 $('st').textContent=MK[x.id]?'marked: '+MK[x.id].mark:'';$('note').value=MK[x.id]?MK[x.id].note||'':'';$('prog').textContent=Object.keys(MK).length+' marked';
 for(const y of LST)y.fit=0;W2=first(x);lst();draw()}
function go(d){if(d<0&&HIST.length)ix=HIST.pop();else ix=Math.max(0,Math.min(LST.length-1,ix+d));show()}
// after a mark on a borrowed or lending sheet, walk to the next sheet beside it that is waiting for a position
function onward(from){const W=LST.map((y,k)=>[y,k]).filter(([y])=>y.id!=from.id&&waiting(y));if(!W.length)return null;
 const d=y=>Math.hypot(y.nw[0]-from.nw[0],y.nw[1]-from.nw[1])-((from.nb||[]).includes(y.id)?100:0);
 return W.sort((a,b)=>d(a[0])-d(b[0]))[0][1]}
async function mark(k){const x=LST[ix];
 if(k=='ok'&&ME){measure();return}                        // look at the moved sheet first, then press o again
 if(k=='ok'&&x.placed&&LOADED!=x.id)return;               // not on screen yet
 const rec={mark:k,note:$('note').value,name:x.name,view:W2,t:new Date().toISOString()},was=W2;
 if(x.placed){rec.move_m=[Math.round(VS[1]*111320*Math.cos(x.nw[0]*Math.PI/180)),Math.round(VS[0]*110574)];
  const n=was=='nb'?nbMove(x):null;if(n){rec.from=n.from;rec.steps=n.steps;rec.far=n.far}else if(was=='kept'){const o=MK[x.id];rec.from=o.from;rec.steps=o.steps;rec.far=o.far}}
 MK[x.id]=rec;await fetch('/api/mark',{method:'POST',body:JSON.stringify({id:x.id,...rec})});
 const j=x.placed&&(was=='nb'||k=='ok')?onward(x):null;
 if(j==null)go(1);else{HIST.push(ix);ix=j;show()}}
document.addEventListener('keydown',e=>{if(e.target.tagName=='INPUT'&&e.target.type!='checkbox'&&e.target.type!='range')return;
 const k=e.key;if(k=='o')mark('ok');else if(k=='f')mark('flag');else if(k=='n')mark('place');else if(k=='c')cycle();else if(k=='p')measure();else if(k=='u'||k=='Backspace')undo();else if(k=='Escape'&&HALF){HALF=null;peek(false);drawPts()}
 else if(k=='s')bm();else if(k=='m'){$('mul').checked=!$('mul').checked;blend()}else if(k=='ArrowRight')go(1);else if(k=='ArrowLeft')go(-1)});
(async()=>{LST=await (await fetch('/api/order')).json();MK=await (await fetch('/api/marks')).json();PT=await (await fetch('/api/points')).json();
 for(const x of LST)BYID[x.id]=x;
 let f=LST.findIndex(todo);if(f<0)f=LST.findIndex(waiting);if(f<0)f=LST.findIndex(x=>!MK[x.id]);ix=f<0?0:f;show()})();
</script>"""
_DEM = None
def height(lat, lon):
    """Height today at a point, metres (Copernicus GLO-30 tiles on disk; a surface model, so tree tops count). None off the tiles."""
    global _DEM
    import rasterio
    tile = f"Copernicus_DSM_COG_10_N{math.floor(lat):02d}_00_E{math.floor(lon):03d}_00_DEM.tif"
    if not (D / "dem-glo30" / tile).exists(): return None
    with LOCK:
        if _DEM is None: _DEM = rasterio.open(D / "dem-glo30/all.vrt")
        h = float(next(_DEM.sample([(lon, lat)]))[0])
    return round(h) if h > -1000 else None
def ann(sid, which):
    d = placement(sid, which)
    iiif = f"https://iiif.maparchive.vn/iiif/{sid}"
    if sid not in sizes:
        i = T.get_image_info(iiif); sizes[sid] = (i["width"], i["height"])
    a = G.annotation(iiif, *sizes[sid], [(d["corners"][c], d["wgs84"][c]) for c in CORNERS], [d["corners"][c] for c in CORNERS])
    a["items"][0]["id"] = f"http://127.0.0.1:{PORT}/{which}/{sid}#annotation"
    return a
def index():
    rows = []
    for sid, d in sorted(sheets.items(), key=lambda kv: kv[1].get("name") or ""):
        base = f"http://127.0.0.1:{PORT}"
        link = lambda w: "https://viewer.allmaps.org/?url=" + quote(f"{base}/{w}/{sid}.json", safe="")
        rows.append(f"<tr><td>{html.escape(d.get('name') or sid)}</td><td><a target=_blank href='{link('live')}'>live</a></td>"
                    f"<td><a target=_blank href='{link('corr')}'>corrected</a></td><td><a target=_blank href='{link('both')}'>both</a></td></tr>")
    return ("<meta charset=utf-8><title>561 annotations (local)</title><h3>Series 561, local annotations (nothing pushed)</h3>"
            "<p>live = stored corners; corrected = option C dry run; both = corrected on top of live.</p><table cellpadding=4>" + "".join(rows) + "</table>")
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _send(self, code, body, ctype):
        b = body.encode(); self.send_response(code)
        for k, v in (("Content-Type", ctype), ("Content-Length", str(len(b))), ("Access-Control-Allow-Origin", "*"),
                     ("Access-Control-Allow-Private-Network", "true")): self.send_header(k, v)
        self.end_headers(); self.wfile.write(b)
    def do_POST(self):
        if self.path not in ("/api/mark", "/api/points"): return self._send(404, "?", "text/plain")
        b = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
        if self.path == "/api/points":
            sid = b["id"]
            if sid not in sheets: return self._send(404, "unknown sheet", "text/plain")
            Mi = osm.fit(sheets[sid])[1]
            for q in b["pairs"]:
                px = Mi @ [*osm.merc(q["old_live"][1], q["old_live"][0]), 1]; q["pixel"] = [round(float(px[0]), 1), round(float(px[1]), 1)]
            with LOCK:
                P = points()
                if b["pairs"]: P[sid] = {"name": b["name"], "pairs": b["pairs"]}
                else: P.pop(sid, None)
                POINTS.write_text(json.dumps(P, indent=1))
            return self._send(200, "{}", "application/json")
        m = marks(); m[b["id"]] = {k: b[k] for k in ("mark", "note", "name", "view", "t", "move_m", "from", "steps", "far") if k in b}
        MARKS.write_text(json.dumps(m, indent=1)); self._send(200, "{}", "application/json")
    def do_OPTIONS(self): self._send(204, "", "text/plain")
    def do_GET(self):
        p = self.path.split("?")[0].strip("/")
        try:
            if p == "": return self._send(200, index(), "text/html; charset=utf-8")
            if p == "approve": return self._send(200, APPROVE, "text/html; charset=utf-8")
            if p == "measure": return self._send(200, HERE.with_name("measure_page_561.html").read_text(), "text/html; charset=utf-8")
            if p.startswith("ov/"):
                _, which, name = p.split("/", 2); sid, ext = name.rsplit(".", 1)
                if sid not in sheets or which not in ("live", "corr", "terr"): return self._send(404, "unknown", "text/plain")
                path, meta = warped(sid, which, SHARP if "sharp" in self.path else OVW)
                if ext == "json": return self._send(200, json.dumps(meta), "application/json")
                b = path.read_bytes(); self.send_response(200)
                for k, v in (("Content-Type", "image/webp"), ("Content-Length", str(len(b))), ("Cache-Control", "max-age=600")): self.send_header(k, v)
                self.end_headers(); self.wfile.write(b); return
            if p == "api/height":
                q = dict(kv.split("=") for kv in self.path.split("?")[1].split("&"))
                return self._send(200, json.dumps({"m": height(float(q["lat"]), float(q["lon"]))}), "application/json")
            if p == "api/order": return self._send(200, json.dumps(order()), "application/json")
            if p == "api/points": return self._send(200, json.dumps(points()), "application/json")
            if p == "api/marks": return self._send(200, json.dumps(marks()), "application/json")
            if p == "favicon.ico": return self._send(204, "", "image/x-icon")
            if "/" not in p: return self._send(404, "not found", "text/plain")
            which, name = p.split("/", 1); sid = name.removesuffix(".json")
            if sid not in sheets: return self._send(404, "unknown sheet", "text/plain")
            if which == "live": a = ann(sid, "live")
            elif which in DIRS: a = ann(sid, which)
            elif which == "both":
                a = ann(sid, "live"); b = ann(sid, "corr"); a["items"] += b["items"]; a["items"][0]["id"] += "-live"; a["items"][1]["id"] += "-corr"
            else: return self._send(404, "?", "text/plain")
            self._send(200, json.dumps(a), "application/ld+json")
        except Exception as e:
            self._send(500, f"{type(e).__name__}: {e}", "text/plain")
print(f"{len(sheets)} sheets; http://127.0.0.1:{PORT}/", flush=True)
ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
