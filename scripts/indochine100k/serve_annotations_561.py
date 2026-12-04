"""Serve series-561 georeference annotations from this machine so the Allmaps viewer can show a whole sheet
(mask, placement) WITHOUT pushing anything to Allmaps or production.
  live      = the stored corners of the sheet file (what our pipeline holds)
  corrected = the option-C dry-run copy (work/indochine-100k/correction-561-c/)
  both      = one annotation page with the two, the corrected one on top
Run from the main checkout root:  python3 <worktree>/scripts/indochine100k/serve_annotations_561.py [--port 8797]
Open http://127.0.0.1:8797/ and pick a sheet. Binds to 127.0.0.1 only. The viewer page (viewer.allmaps.org) fetches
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
    def do_OPTIONS(self): self._send(204, "", "text/plain")
    def do_GET(self):
        p = self.path.split("?")[0].strip("/")
        try:
            if p == "": return self._send(200, index(), "text/html; charset=utf-8")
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
