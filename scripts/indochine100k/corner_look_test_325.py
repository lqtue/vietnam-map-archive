#!/usr/bin/env python3
"""Blind click page: 6 corner windows (1st edition), click the map corner. No marks shown.
Answers in crop pixels -> work/indochine-100k/corner-audit-325/look-test/answers.json"""
import json, sys
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path
D = Path(__file__).resolve().parents[2] / "work/indochine-100k/corner-audit-325/look-test"
N = len(json.loads((D / "key.json").read_text()))
A = D / "answers.json"
PAGE = """<!doctype html><meta charset=utf-8><title>Corner look</title>
<style>body{font:15px system-ui;margin:12px;background:#222;color:#eee}#w{position:relative;display:inline-block;cursor:none;overflow:hidden}.ln{position:absolute;background:#f0f;pointer-events:none;display:none}#lh{left:0;width:100%;height:1px}#lv{top:0;height:100%;width:1px}
img{width:900px;height:900px;image-rendering:pixelated;display:block}#m{position:absolute;width:14px;height:14px;margin:-8px;border:2px solid #0ff;border-radius:50%;display:none;pointer-events:none}</style>
<p>Click the exact <b>corner of the map</b> (where the two map edges meet). Click again to move it.
<b>Enter</b> = save and next · <b>n</b> = no corner visible · ←/→ move. <span id=s></span></p>
<div id=w><img id=im><div id=m></div><div id=lh class=ln></div><div id=lv class=ln></div></div>
<script>
let i=0,N=NNN,ans={},cur=null;const S=900/600;
fetch('/a').then(r=>r.json()).then(a=>{ans=a;show()});
function show(){im.src='/img/'+i+'.png';cur=ans[i]&&ans[i].xy?ans[i].xy:null;mark();
 s.textContent=(i+1)+' of '+N+(ans[i]?' (saved)':'')+' · done '+Object.keys(ans).length;}
function mark(){if(!cur){m.style.display='none';return}m.style.display='block';m.style.left=cur[0]*S+'px';m.style.top=cur[1]*S+'px'}
w.onmousemove=e=>{const r=w.getBoundingClientRect();lh.style.display=lv.style.display='block';lh.style.top=(e.clientY-r.top)+'px';lv.style.left=(e.clientX-r.left)+'px'};
w.onmouseleave=()=>{lh.style.display=lv.style.display='none'};
w.onclick=e=>{const r=im.getBoundingClientRect();cur=[(e.clientX-r.left)/S,(e.clientY-r.top)/S];mark()};
function save(v){ans[i]=v;fetch('/save',{method:'POST',body:JSON.stringify({i,v})});if(i<N-1)i++;show()}
onkeydown=e=>{if(e.key=='Enter'&&cur)save({xy:cur});else if(e.key=='n')save({status:'none'});
 else if(e.key=='ArrowRight'&&i<N-1){i++;show()}else if(e.key=='ArrowLeft'&&i>0){i--;show()}};
</script>""".replace("NNN", str(N))
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send(self, b, t):
        self.send_response(200); self.send_header("Content-Type", t); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if self.path == "/": self.send(PAGE.encode(), "text/html")
        elif self.path == "/a": self.send(A.read_bytes() if A.exists() else b"{}", "application/json")
        elif self.path.startswith("/img/"): self.send((D / "img" / Path(self.path).name).read_bytes(), "image/png")
    def do_POST(self):
        d = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        a = json.loads(A.read_text()) if A.exists() else {}
        a[str(d["i"])] = d["v"]; A.write_text(json.dumps(a, indent=1)); self.send(b"ok", "text/plain")
HTTPServer(("127.0.0.1", int(sys.argv[1]) if len(sys.argv) > 1 else 8818), H).serve_forever()
