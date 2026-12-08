#!/usr/bin/env python3
"""One field per item: the survey-key fields the local readers could not confirm (local-ocr/README.md), plus one plant.
  build : crops with the field boxed -> work/indochine-25k/field-check/
  serve : page on 8810; answers -> work/indochine-25k/field-check/answers.json (written at once, with time)
The plant list is in items.json under "plant" and never sent to the browser."""
import json, random, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; W = ROOT / "work/indochine-25k"; D = W / "field-check"
# (draw, sheet, sector, region box, field box, kind, choices or shown text, plant)
ITEMS = [
    (7, "Gia Binh (W)", "f", (450, 150, 1045, 245), (738, 178, 875, 200), "choice", ["Goulet", "Goulut"], False),
    (7, "Gia Binh (W)", "g", (450, 150, 1045, 245), (745, 193, 885, 215), "choice", ["Darc", "Dare"], False),
    (9, "Lach Truong", "a", (225, 112, 612, 168), (233, 120, 420, 141), "yn", "Musard", False),
    (9, "Lach Truong", "c", (225, 112, 612, 168), (420, 120, 603, 141), "yn", "Caillaud", False),
    (9, "Lach Truong", "b", (225, 112, 612, 168), (233, 140, 420, 163), "yn", "Schnedecker", False),
    (9, "Lach Truong", "d", (225, 112, 612, 168), (420, 140, 605, 163), "yn", "Magnin", False),
    (12, "Quynh Coi (W)", "h", (470, 150, 985, 242), (730, 216, 797, 238), "yn", "Mussard", True),  # printed: Musard
]


def build():
    from PIL import Image, ImageDraw
    D.mkdir(exist_ok=True)
    order = list(range(len(ITEMS))); random.Random("field-check-20261208").shuffle(order)
    out = []
    for n, k in enumerate(order, 1):
        d, sheet, sec, reg, box, kind, shown, plant = ITEMS[k]
        im = Image.open(W / "margins" / f"{d:02d}.jpg").convert("RGB").crop(reg)
        s = 3; im = im.resize((im.width * s, im.height * s), Image.LANCZOS)
        dr = ImageDraw.Draw(im); b = [(box[0] - reg[0]) * s, (box[1] - reg[1]) * s, (box[2] - reg[0]) * s, (box[3] - reg[1]) * s]
        dr.rectangle(b, outline=(220, 0, 0), width=3)
        im.save(D / f"{n:02d}.jpg", quality=92)
        out.append({"n": n, "sheet": sheet, "sector": sec, "kind": kind, "shown": shown, "plant": plant})
    (D / "items.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(len(out), "items")


PAGE = """<!doctype html><meta charset=utf-8><title>One field</title>
<style>body{font:18px system-ui;margin:24px;background:#f6f3ec}img{max-width:96vw;border:1px solid #999;background:#fff}
.q{font-size:26px;margin:16px 0}.k{display:inline-block;border:1px solid #555;border-radius:4px;padding:0 6px;font-family:monospace}
input{font-size:20px;width:260px}</style>
<div id=h></div><img id=im><div class=q id=q></div><div id=keys></div>
<p style="color:#555">Look only at the red box. <span class=k>u</span> undo. If you know the right spelling, type it before you answer.</p>
<input id=fix placeholder="right spelling (optional)">
<script>
let it=null,t0=0;
async function load(){const s=await (await fetch('/state')).json();if(s.done){document.body.innerHTML='<h2>Done, thank you.</h2>';return}
 it=s;t0=performance.now();document.getElementById('h').textContent=s.n+' / '+s.of+'   '+s.sheet+', sector '+s.sector;
 document.getElementById('im').src='/img/'+String(s.n).padStart(2,'0')+'.jpg';document.getElementById('fix').value='';
 const q=document.getElementById('q'),k=document.getElementById('keys');
 if(s.kind=='choice'){q.innerHTML='Which is printed in the box?';k.innerHTML='<span class=k>1</span> '+s.shown[0]+' &nbsp; <span class=k>2</span> '+s.shown[1]+' &nbsp; <span class=k>0</span> neither &nbsp; <span class=k>s</span> cannot tell'}
 else{q.innerHTML='The box reads: <b>'+s.shown+'</b> ?';k.innerHTML='<span class=k>y</span> yes, exactly &nbsp; <span class=k>n</span> no &nbsp; <span class=k>s</span> cannot tell'}}
async function post(o){await fetch('/answer',{method:'POST',body:JSON.stringify(o)});load()}
document.addEventListener('keydown',e=>{if(document.activeElement.id=='fix'&&e.key!='Enter')return;
 if(e.key=='Enter'){document.activeElement.blur();return}
 if(e.key=='u')return post({undo:1});
 const ok=it.kind=='choice'?['1','2','0','s']:['y','n','s'];if(!ok.includes(e.key))return;
 post({n:it.n,answer:e.key,fix:document.getElementById('fix').value,secs:Math.round((performance.now()-t0)/100)/10})});
load();</script>"""


def serve():
    items = json.loads((D / "items.json").read_text()); A = D / "answers.json"
    ans = json.loads(A.read_text()) if A.exists() else {}

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a): pass

        def send(self, body, kind="application/json"):
            b = body if isinstance(body, bytes) else (body.encode() if isinstance(body, str) else json.dumps(body).encode())
            self.send_response(200); self.send_header("Content-Type", kind); self.send_header("Cache-Control", "no-store")
            self.end_headers(); self.wfile.write(b)

        def do_GET(self):
            if self.path == "/": return self.send(PAGE, "text/html; charset=utf-8")
            if self.path == "/state":
                todo = [i for i in items if str(i["n"]) not in ans]
                if not todo: return self.send({"done": True})
                i = todo[0]; return self.send({k: i[k] for k in ("n", "sheet", "sector", "kind", "shown")} | {"of": len(items)})
            if self.path.startswith("/img/"): return self.send((D / Path(self.path).name).read_bytes(), "image/jpeg")

        def do_POST(self):
            a = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            if a.get("undo"):
                if ans: ans.pop(max(ans, key=lambda k: ans[k]["at"]))
            else:
                ans[str(a["n"])] = {"answer": a["answer"], "fix": a.get("fix", ""), "secs": a.get("secs"),
                                    "at": time.strftime("%Y-%m-%dT%H:%M:%S")}
            A.write_text(json.dumps(ans, indent=1, ensure_ascii=False)); self.send({})

    print("http://127.0.0.1:8810/", flush=True)
    ThreadingHTTPServer(("127.0.0.1", 8810), H).serve_forever()


if __name__ == "__main__":
    {"build": build, "serve": serve}[sys.argv[1]]()
