#!/usr/bin/env python3
"""1st edition (series 325): Tuệ's look at the 12 sheets held only on the name check. Rule: place-61-325.md ('Name holds').

    VMA_TILES_R2=1 python3 names_325.py prep    # list + small pictures of the 2nd-edition sheet in each cell (tiles host only)
    python3 names_325.py serve                  # port 8820: 1st edition left, 2nd edition right; y / n / u"""
import io, json, os, sys, datetime
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[2] / "work/indochine-100k"
O = ROOT / "offgrid-325"
N = O / "names"
PICS1 = [O / "pictures", ROOT / "v3-test-325/pictures"]


def prep():
    assert os.environ.get("VMA_TILES_R2") == "1", "set VMA_TILES_R2=1"
    import requests
    sys.path.insert(0, str(HERE.parents[2] / "work/core"))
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
        return get(url, *a, **k)
    I._vma_get = only_s
    cells2 = {}
    for r in json.loads((ROOT / "grid-cells-561.json").read_text())["rows"]:
        cells2.setdefault((round(r["x_left"] - 700, 1), round(r["y_bottom"] - 1000, 1)), []).append(r)
    rows = []
    for f in ["move-test15.json", "move-eye.json", "move-click17.json"]:
        for r in json.loads((O / f).read_text())["rows"]:
            if r["held"] and all(h.startswith("2 name") for h in r["held"]):
                sec = cells2[tuple(r["cell"])][0]
                rows.append(dict(sheet=r["id"], name=r["name"], second=sec["sheet"], second_name=sec["name"], src=f))
    (N / "pics").mkdir(parents=True, exist_ok=True)
    for r in rows:
        out = N / "pics" / f"{r['second']}.jpg"
        if not out.exists():
            base = f"https://iiif.maparchive.vn/iiif/{r['second']}"
            info = I.get_image_info(base)
            w, h = info["width"], info["height"]
            im = I.fetch_crop_level0(base, 0, 0, w, h, 1100)
            im.convert("RGB").save(out, quality=88)
        print(r["name"], "/", r["second_name"], "| requests so far:", count[0], flush=True)
    (N / "list.json").write_text(json.dumps(dict(sheets=rows), indent=1, ensure_ascii=False))


PAGE = """<!doctype html><meta charset=utf-8><title>same ground?</title>
<style>body{font:15px sans-serif;margin:8px;background:#222;color:#eee}#g{display:flex;gap:8px}#g div{flex:1}
.box{height:84vh;overflow:hidden;background:#111;position:relative;cursor:grab}
.box img{position:absolute;left:0;top:0;transform-origin:0 0;user-select:none;-webkit-user-drag:none}#t{font-size:18px}</style>
<div id=t></div><div id=g></div>
<p>Scroll to zoom, drag to move, double-click to reset. Same ground on both (coast, rivers, towns)? <b>y</b> = yes, renamed; <b>n</b> = different ground; <b>u</b> = undo</p>
<script>let s;function load(){fetch('/state').then(r=>r.json()).then(d=>{s=d;if(d.done){t.textContent='All done. Thank you.';g.innerHTML='';return}
t.textContent=d.left+' left';g.innerHTML='<div>1st edition: <b>'+d.name+'</b><div class=box><img src="/pic?k=1&s='+d.sheet+'"></div></div><div>2nd edition, same cell: <b>'+d.second_name+'</b><div class=box><img src="/pic?k=2&s='+d.sheet+'"></div></div>';
document.querySelectorAll('.box').forEach(zoom)})}
function zoom(b){const im=b.querySelector('img');let z=1,x=0,y=0,drag=null;
const put=()=>im.style.transform='translate('+x+'px,'+y+'px) scale('+z+')';
const fit=()=>{z=Math.min(b.clientWidth/im.naturalWidth,b.clientHeight/im.naturalHeight);x=(b.clientWidth-im.naturalWidth*z)/2;y=0;put()};
im.onload=fit;b.ondblclick=fit;
b.onwheel=e=>{e.preventDefault();const r=b.getBoundingClientRect(),mx=e.clientX-r.left,my=e.clientY-r.top,k=Math.exp(-e.deltaY*0.0015);
x=mx-(mx-x)*k;y=my-(my-y)*k;z*=k;put()};
b.onmousedown=e=>{drag=[e.clientX-x,e.clientY-y];b.style.cursor='grabbing'};
onmouseup=()=>{drag=null;document.querySelectorAll('.box').forEach(q=>q.style.cursor='grab')};
b.onmousemove=e=>{if(drag){x=e.clientX-drag[0];y=e.clientY-drag[1];put()}}}
function send(a){fetch('/answer',{method:'POST',body:JSON.stringify({sheet:s&&s.sheet,a})}).then(load)}
onkeydown=e=>{if((e.key=='y'||e.key=='n')&&!s.done)send(e.key);if(e.key=='u')send('u')};load()</script>"""


def serve():
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    from PIL import Image
    rows = json.loads((N / "list.json").read_text())["sheets"]
    F = N / "answers.json"
    A = json.loads(F.read_text()) if F.exists() else {"answers": {}, "log": []}

    def state():
        left = [r for r in rows if r["sheet"] not in A["answers"]]
        return dict(done=True) if not left else dict(done=False, left=len(left), **left[0])

    def pic(k):
        st = state()
        if k == "1":
            p = next(d / f"{st['sheet']}.jpg" for d in PICS1 if (d / f"{st['sheet']}.jpg").exists())
        else:
            p = N / "pics" / f"{st['second']}.jpg"
        return p.read_bytes()

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def send(self, body, ct):
            self.send_response(200); self.send_header("Content-Type", ct); self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(body)

        def do_GET(self):
            if self.path == "/":
                self.send(PAGE.encode(), "text/html; charset=utf-8")
            elif self.path == "/state":
                self.send(json.dumps(state(), ensure_ascii=False).encode(), "application/json")
            elif self.path.startswith("/pic"):
                self.send(pic(self.path.split("k=")[1][0]), "image/jpeg")

        def do_POST(self):
            d = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            if d["a"] == "u":
                if A["log"]:
                    A["answers"].pop(A["log"].pop()["sheet"], None)
            elif d.get("sheet"):
                A["answers"][d["sheet"]] = d["a"]
                A["log"].append(dict(sheet=d["sheet"], a=d["a"], t=datetime.datetime.now().isoformat(timespec="seconds")))
            F.write_text(json.dumps(A, indent=1, ensure_ascii=False))
            self.send(b"{}", "application/json")

    print("http://127.0.0.1:8820/", flush=True)
    ThreadingHTTPServer(("127.0.0.1", 8820), H).serve_forever()


if __name__ == "__main__":
    {"prep": prep, "serve": serve}[sys.argv[1]]()
