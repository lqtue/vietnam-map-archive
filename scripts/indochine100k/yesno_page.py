"""Local yes/no page for training labels (not test labels: a proposed answer anchors the viewer).

python3 yesno_page.py <tick-harvest-all dir> <proposals.json> <answers.json> [port 8795]
proposals.json: [{"i","crop","axis","text","target"}]; the page shows the crop and the proposed label, e.g. 22G,20'.
Keys: y = the crop says this, n = it does not, s = skip / can't tell, h = hand-written annotation (left out of training), left/right = move, z = undo last.
Answers are written to answers.json at once (atomic): {crop: {"answer": "y"|"n"|"s"|"h", "secs"}}."""
import json, os, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HARV, PROP, ANS = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
PORT = int(sys.argv[4]) if len(sys.argv) > 4 else 8795
P = json.loads(PROP.read_text())
A = json.loads(ANS.read_text()) if ANS.exists() else {}
PAGE = """<!doctype html><meta charset=utf-8><title>Yes/no</title>
<style>body{font:16px system-ui;margin:16px;background:#f4f4f0}#img{max-width:calc(100vw - 40px);max-height:66vh;border:1px solid #999;background:#fff}
#q{font:34px ui-monospace,monospace;margin:10px 0}.k{font:13px ui-monospace,monospace;background:#ddd;padding:1px 5px;border-radius:3px}</style>
<div id=pos></div><img id=img><div id=q></div>
<div><span class=k>y</span> yes, it says this &nbsp; <span class=k>n</span> no &nbsp; <span class=k>s</span> skip &nbsp; <span class=k>h</span> hand-written note on it &nbsp;
<span class=k>z</span> undo &nbsp; <span class=k>&larr;</span><span class=k>&rarr;</span> move</div>
<script>let S=[],k=0,t0=0;const $=i=>document.getElementById(i);
async function load(){S=await(await fetch('/state')).json();k=Math.max(0,S.findIndex(o=>!o.a));show()}
function show(){const o=S[k];if(!o){$('q').textContent='all done';return}$('img').src='/img/'+o.i;$('pos').textContent=(k+1)+' / '+S.length+' ('+S.filter(o=>o.a).length+' answered)'+(o.a?' saved: '+o.a:'');
$('q').textContent='does it say '+o.text+' ?  ('+o.axis+')';t0=performance.now()}
async function put(a){const o=S[k];await fetch('/ans',{method:'POST',body:JSON.stringify({i:o.i,a:a,secs:(performance.now()-t0)/1000})});o.a=a;if(k<S.length-1)k++;show()}
document.onkeydown=e=>{if(e.key=='y'||e.key=='n'||e.key=='s'||e.key=='h')put(e.key);else if(e.key=='z'){k=Math.max(0,k-1);S[k].a=null;fetch('/ans',{method:'POST',body:JSON.stringify({i:S[k].i,a:null,secs:0})});show()}
else if(e.key=='ArrowRight'&&k<S.length-1){k++;show()}else if(e.key=='ArrowLeft'&&k>0){k--;show()}};load()</script>"""

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send(self, body, ct):
        self.send_response(200); self.send_header("Content-Type", ct); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        if self.path == "/": self.send(PAGE.encode(), "text/html")
        elif self.path == "/state":
            self.send(json.dumps([{"i": o["i"], "text": o["text"], "axis": o["axis"], "a": (A.get(o["crop"]) or {}).get("answer")} for o in P]).encode(), "application/json")
        elif self.path.startswith("/img/"):
            o = P[int(self.path[5:])]; self.send((HARV / "crops" / o["crop"]).read_bytes(), "image/png")
    def do_POST(self):
        d = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        o = P[d["i"]]
        if d["a"] is None: A.pop(o["crop"], None)
        else: A[o["crop"]] = {"answer": d["a"], "secs": round(d["secs"], 1), "text": o["text"]}
        tmp = ANS.with_suffix(".tmp"); tmp.write_text(json.dumps(A, indent=0)); os.replace(tmp, ANS)
        self.send(b"ok", "text/plain")

ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
