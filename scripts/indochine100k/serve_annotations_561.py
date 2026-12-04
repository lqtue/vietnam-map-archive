"""Serve series-561 georeference annotations from this machine so the Allmaps viewer can show a whole sheet
(mask, placement) WITHOUT pushing anything to Allmaps or production.
  live      = the stored corners of the sheet file (what our pipeline holds)
  corrected = the option-C dry-run copy (work/indochine-100k/correction-561-c/)
  both      = one annotation page with the two, the corrected one on top
Run from the main checkout root:  python3 <worktree>/scripts/indochine100k/serve_annotations_561.py [--port 8797]
Open http://127.0.0.1:8797/ and pick a sheet, or http://127.0.0.1:8797/approve for the approve page
(risk-ordered; keys o = ok, f = flag, n = needs hand placement, arrows = next/previous; saved to
work/indochine-100k/approve-561-marks.json in the main checkout). Binds to 127.0.0.1 only. The viewer page (viewer.allmaps.org) fetches
the annotation from your browser, and the scan tiles from iiif.maparchive.vn (one sheet at a time, interactive).
Safari blocks https pages from reading http://127.0.0.1: use Chrome or Firefox."""
import html, json, sys, socket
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
import time
MARKS = D / "approve-561-marks.json"
KNOWN_BAD = ("Phu Diên Châu (W)", "Ban Khana (W)", "Kralanh (W)")
def order():
    """Risk order: unplaced, flagged (verdict), known faults, then the rest by a geometry proxy (scale_gap + aspect_err, high first).
    The proxy is NOT the label-confirmed / unconfirmed split of the preprint."""
    out = []
    for f in sorted(D.glob("*-*-*-*-*.json")):
        d = json.loads(f.read_text())
        if not isinstance(d, dict): continue
        sid = f.stem; placed = sid in sheets
        if not placed: g, r = "0 unplaced", 0
        elif d["name"] in KNOWN_BAD: g, r = "1 known fault", 0
        elif d.get("verdict"): g, r = "2 flagged", 0
        else: g, r = "3 rest (proxy order)", -(d.get("scale_gap") or 0) - (d.get("aspect_err") or 0)
        out.append({"id": sid, "name": d.get("name"), "group": g, "placed": placed, "note": "; ".join(d.get("verdict") or [])[:80], "_r": r})
    out.sort(key=lambda x: (x["group"], x["_r"], x["name"] or ""))
    for x in out: x.pop("_r")
    return out
def marks():
    return json.loads(MARKS.read_text()) if MARKS.exists() else {}
APPROVE = r"""<!doctype html><meta charset=utf-8><title>Approve 561</title>
<style>body{margin:0;font:14px system-ui;display:flex;flex-direction:column;height:100vh}
#bar{padding:6px 10px;background:#f4f1ea;display:flex;gap:8px;align-items:center;flex-wrap:wrap}
button{font:14px system-ui;padding:5px 10px;cursor:pointer}.ok{background:#b8e6b8}.fl{background:#f5b5b5}.np{background:#f5dd9a}
#f{flex:1;border:0}#note{width:260px}#list{max-height:30vh;overflow:auto;font-size:12px;background:#fff;border-bottom:1px solid #ccc;display:none}
#list div{padding:2px 8px;cursor:pointer}#list div.cur{background:#dde}</style>
<div id=bar><b id=nm></b> <span id=grp></span> <span id=st></span>
<button onclick="go(-1)">&larr;</button><button onclick="go(1)">&rarr;</button>
<button class=ok onclick="mark('ok')">ok (o)</button><button class=fl onclick="mark('flag')">flag (f)</button><button class=np onclick="mark('place')">needs hand placement (n)</button>
<input id=note placeholder="note (optional)"> view: <select id=view onchange="show()"><option value=both>both (corrected on top)<option value=corr>corrected<option value=live>live</select>
<button onclick="list.style.display=list.style.display=='block'?'none':'block'">list</button> <span id=prog></span> <a id=ext target=_blank style="display:none">open in new tab</a></div>
<div id=list></div><iframe id=f allow="local-network-access *; local-network *; loopback-network *"></iframe>
<script>
let L=[],M={},i=0;const $=id=>document.getElementById(id),list=$('list');
async function init(){L=await (await fetch('/api/order')).json();M=await (await fetch('/api/marks')).json();
 const first=L.findIndex(x=>!M[x.id]);i=first<0?0:first;draw();show()}
function draw(){list.innerHTML=L.map((x,k)=>`<div class="${k==i?'cur':''}" onclick="i=${k};show()">${k+1}. ${x.name} <i>${x.group.slice(2)}</i> ${M[x.id]?'['+M[x.id].mark+']':''}</div>`).join('')}
function show(){const x=L[i];$('nm').textContent=(i+1)+'/'+L.length+'  '+x.name;$('grp').textContent=x.group.slice(2)+(x.note?' — '+x.note:'');
 $('st').textContent=M[x.id]?'marked: '+M[x.id].mark:'';$('note').value=M[x.id]?M[x.id].note||'':'';
 $('prog').textContent=Object.keys(M).length+' marked';
 if(x.placed){const u='https://viewer.allmaps.org/?url='+encodeURIComponent(location.origin.replace('localhost','127.0.0.1')+'/'+$('view').value+'/'+x.id+'.json');
  $('f').removeAttribute('srcdoc');$('f').src=u;$('ext').href=u;$('ext').style.display='inline'}
 else{$('ext').style.display='none';$('f').srcdoc='<body style="font:20px system-ui;padding:40px"><b>No placement for this sheet.</b><br><br>The pipeline stopped (nothing stored), so there is no map to show.<br>Press <b>n</b> (needs hand placement) or the right arrow.</body>'}
 draw()}
function go(d){i=Math.max(0,Math.min(L.length-1,i+d));show()}
async function mark(m){const x=L[i];M[x.id]={mark:m,note:$('note').value,name:x.name,view:$('view').value,t:new Date().toISOString()};
 await fetch('/api/mark',{method:'POST',body:JSON.stringify({id:x.id,...M[x.id]})});go(1)}
document.addEventListener('keydown',e=>{if(e.target.tagName=='INPUT')return;
 if(e.key=='o')mark('ok');else if(e.key=='f')mark('flag');else if(e.key=='n')mark('place');
 else if(e.key=='ArrowRight')go(1);else if(e.key=='ArrowLeft')go(-1)});
init();
</script>"""
sizes = {}
def ann(sid, which):
    d = sheets[sid] if which == "live" else json.loads((D / "correction-561-c" / f"{sid}.json").read_text())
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
        if self.path != "/api/mark": return self._send(404, "?", "text/plain")
        b = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
        m = marks(); m[b["id"]] = {k: b[k] for k in ("mark", "note", "name", "view", "t")}
        MARKS.write_text(json.dumps(m, indent=1)); self._send(200, "{}", "application/json")
    def do_OPTIONS(self): self._send(204, "", "text/plain")
    def do_GET(self):
        p = self.path.split("?")[0].strip("/")
        try:
            if p == "": return self._send(200, index(), "text/html; charset=utf-8")
            if p == "approve": return self._send(200, APPROVE, "text/html; charset=utf-8")
            if p == "api/order": return self._send(200, json.dumps(order()), "application/json")
            if p == "api/marks": return self._send(200, json.dumps(marks()), "application/json")
            if p == "favicon.ico": return self._send(204, "", "image/x-icon")
            if "/" not in p: return self._send(404, "not found", "text/plain")
            which, name = p.split("/", 1); sid = name.removesuffix(".json")
            if sid not in sheets: return self._send(404, "unknown sheet", "text/plain")
            if which == "live": a = ann(sid, "live")
            elif which == "corr": a = ann(sid, "corr")
            elif which == "both":
                a = ann(sid, "live"); b = ann(sid, "corr"); a["items"] += b["items"]; a["items"][0]["id"] += "-live"; a["items"][1]["id"] += "-corr"
            else: return self._send(404, "?", "text/plain")
            self._send(200, json.dumps(a), "application/ld+json")
        except Exception as e:
            self._send(500, f"{type(e).__name__}: {e}", "text/plain")
print(f"{len(sheets)} sheets; http://127.0.0.1:{PORT}/", flush=True)
ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
