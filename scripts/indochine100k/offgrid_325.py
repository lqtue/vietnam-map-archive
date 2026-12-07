#!/usr/bin/env python3
"""1st edition (series 325): the off-grid live sheets not in the v3 test (41) plus the 7 on-grid live sheets whose
saved corners do not make a standard frame (ratio outside 0.744-0.756). Local only.

    python3 offgrid_325.py list      # writes work/indochine-100k/offgrid-325/draw.json (the 48)
    VMA_TILES_R2=1 python3 offgrid_325.py fetch   # half-size pictures, tiles host only (v3_test_325.fetch)
    python3 offgrid_325.py find      # v3 as tested (exemplars: the same 51 clicked sheets) -> found.json
    python3 offgrid_325.py serve     # eye check, port 8819: 4 corner crops with the found point; y / n / u"""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v3_test_325 as vt

ROOT = vt.ROOT
O = ROOT / "offgrid-325"
ODD7 = ["Phu - Diên (W)", "Mu-Gia (E)", "Phu - Tinh - Gia (W)", "Song- Khone (E)", "Van - Yên (E)", "Viêt - Trì (W)",
        "Muong- Phine (W)"]


def make_list():
    G = {r["id"]: r for r in json.loads((ROOT / "place-61-325/grid-place.json").read_text())["live_159"]}
    test = {r["sheet"] for r in json.loads((ROOT / "v3-test-325/draw.json").read_text())["sheets"]}
    L = vt.live()["first"]
    rows = [dict(sheet=s["id"], name=s["name"], why="off grid") for s in L
            if s["id"] in G and G[s["id"]]["worst_km"] > 0.5 and s["id"] not in test]
    rows += [dict(sheet=s["id"], name=s["name"], why="on grid, odd saved frame") for s in L if s["name"] in ODD7]
    O.mkdir(parents=True, exist_ok=True)
    (O / "draw.json").write_text(json.dumps(dict(sheets=rows), indent=1, ensure_ascii=False))
    print(len(rows), sum(r["why"] == "off grid" for r in rows))


def find():
    import numpy as np
    from PIL import Image
    import frame_finder_325 as v1
    import frame_finder2_325 as v2
    import frame_finder3_325 as v3
    W = ROOT / "place-61-325"
    C = json.loads((W / "points.json").read_text())["sheets"]
    ex = {c: [] for c in vt.CORNERS}
    for j in [s for s, r in C.items() if len(r.get("frame", {})) == 4]:      # same pool as v3_test_325.score
        im = np.asarray(Image.open(W / "pictures" / f"{j}.jpg").convert("L"), float)
        d = np.clip(np.median(im) - im, 0, None)
        for c in vt.CORNERS:
            p = v2.patch(d, *C[j]["frame"][c], 30)
            if p is not None:
                ex[c].append(p)
    v1.W = O
    half = {r["id"]: r["sheet_half"] for r in vt.live()["first"]}
    out = {}
    for r in json.loads((O / "draw.json").read_text())["sheets"]:
        sid = r["sheet"]
        im = np.asarray(Image.open(O / "pictures" / f"{sid}.jpg").convert("L"), float)
        d = np.clip(np.median(im) - im, 0, None)
        v1.HALF[sid] = half.get(sid)
        g = v1.find(O / "pictures" / f"{sid}.jpg", half.get(sid))
        f = None
        if g:
            f = {c: [float(v) for v in v2.refine(d, g[c], ex[c], 20, 30)[0]] for c in vt.CORNERS}
            if not v3.shape_ok(f):
                f = None
        out[sid] = dict(name=r["name"], why=r["why"], frame=f)
        print(r["name"], "answered" if f else "no answer", flush=True)
    (O / "found.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(sum(v["frame"] is not None for v in out.values()), "of", len(out), "answered")


EYE = """<!doctype html><meta charset=utf-8><title>eye check</title>
<style>body{font:15px sans-serif;margin:10px;background:#222;color:#eee}#g{display:grid;grid-template-columns:repeat(4,1fr);gap:6px}
img{width:100%;image-rendering:pixelated;border:1px solid #555}#t{font-size:18px;margin-bottom:6px}</style>
<div id=t></div><div id=g></div>
<p>Is the red cross on the inner frame corner in all 4? <b>y</b> = yes, <b>n</b> = no (you will click it later), <b>u</b> = undo</p>
<script>let s;function load(){fetch('/state').then(r=>r.json()).then(d=>{s=d;if(d.done){t.textContent='All done. Thank you.';g.innerHTML='';return}
t.textContent=d.name+'  ('+d.left+' left)';g.innerHTML=['top left','top right','bottom right','bottom left'].map(c=>
'<div>'+c+'<img src="/crop?s='+d.sheet+'&c='+encodeURIComponent(c)+'"></div>').join('')})}
function send(a){fetch('/answer',{method:'POST',body:JSON.stringify({sheet:s&&s.sheet,a})}).then(load)}
onkeydown=e=>{if(e.key=='y'&&!s.done)send('y');if(e.key=='n'&&!s.done)send('n');if(e.key=='u')send('u')};load()</script>"""


def serve():
    import io
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    from urllib.parse import urlparse, parse_qs
    from PIL import Image, ImageDraw
    found = json.loads((O / "found-snapped.json").read_text())   # snapped (frame_snap_325.py)
    todo = [s for s, v in found.items() if v["frame"]]
    F = O / "eye.json"
    A = json.loads(F.read_text()) if F.exists() else {"answers": {}, "log": []}

    def state():
        left = [s for s in todo if s not in A["answers"]]
        if not left:
            return dict(done=True)
        return dict(done=False, sheet=left[0], name=found[left[0]]["name"], left=len(left))

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def send(self, body, ct):
            self.send_response(200); self.send_header("Content-Type", ct); self.end_headers(); self.wfile.write(body)

        def do_GET(self):
            u = urlparse(self.path); q = parse_qs(u.query)
            if u.path == "/":
                self.send(EYE.encode(), "text/html; charset=utf-8")
            elif u.path == "/state":
                self.send(json.dumps(state()).encode(), "application/json")
            elif u.path == "/crop":
                sid, c = q["s"][0], q["c"][0]
                x, y = found[sid]["frame"][c]
                R = 70
                im = Image.open(O / "pictures" / f"{sid}.jpg").convert("RGB").crop((int(x) - R, int(y) - R, int(x) + R, int(y) + R))
                im = im.resize((4 * R, 4 * R), Image.NEAREST)
                dr = ImageDraw.Draw(im); cx = cy = 2 * R + 2 * (x - int(x))
                for a, b in (((cx - 14, cy), (cx - 4, cy)), ((cx + 4, cy), (cx + 14, cy)), ((cx, cy - 14), (cx, cy - 4)), ((cx, cy + 4), (cx, cy + 14))):
                    dr.line([a, b], fill=(255, 0, 0), width=2)
                b = io.BytesIO(); im.save(b, "PNG"); self.send(b.getvalue(), "image/png")
            else:
                self.send_response(404); self.end_headers()

        def do_POST(self):
            import datetime
            d = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            if d["a"] == "u":
                if A["log"]:
                    A["answers"].pop(A["log"].pop()["sheet"], None)
            elif d.get("sheet"):
                A["answers"][d["sheet"]] = d["a"]
                A["log"].append(dict(sheet=d["sheet"], a=d["a"], t=datetime.datetime.now().isoformat(timespec="seconds")))
            F.write_text(json.dumps(A, indent=1, ensure_ascii=False))
            self.send(b"{}", "application/json")

    print("http://127.0.0.1:8819/", flush=True)
    ThreadingHTTPServer(("127.0.0.1", 8819), H).serve_forever()


def click():
    """Tuệ clicks the corners of the sheets v3 did not answer or that failed the eye check (v3_test_325's page, port 8818)."""
    vt.T = O / "click"
    vt.serve()


if __name__ == "__main__":
    vt.T, vt.PICS = O, O / "pictures"
    {"list": make_list, "fetch": vt.fetch, "find": find, "serve": serve, "click": click}[sys.argv[1]]()
