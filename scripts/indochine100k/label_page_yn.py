"""Gate C label page (series 325): shows the crop and a value; y when the print shows that value, else type the print.
Copied from label_page.py. The value shown is the expected tick, or (planted, about 1 in 6) a wrong one; the page does not
know which (the key is a separate file it never reads). No file name, sheet or reader output reaches the browser.
python3 label_page_yn.py <crops parent dir> [port]   -> writes tick-labels-325c-blind300.json in place (LABELS_YN overrides, for tests)
Keys here: y / Y (yes; bare grade), n (not that value: type the print), x (no label at all), c (cut), u (can't read).

Earlier page's notes, still true:

python3 label_page.py <tick-harvest-all dir> [port] [2|3|325|325b]  (default port 8794; open http://localhost:8794; the third
argument picks the gate's label file; 325b = series-325 gate B, crops dir work/indochine-100k/tick-325b)

The page shows one crop at a time by its index, and the axis. It never sends the target, the file
name, the sheet or any reader output to the browser. Every answer is written to the label file at
once (atomic replace), so you can stop and resume. Seconds per crop are logged.

Answers: the printed label beside the tick nearest the middle of the crop, typed as 15g10, 15.10,
15 10 or 15.1; 15g is a whole grade. The page sets the note "whole grade only, no minutes printed"
ONLY when you mark it: tick the box (or press Shift+Enter) when the label shows a grade with no
minutes at all (not even ,00'). A label printed 24G,00' is typed 24g00 or 24g with the box clear.
Keys: n = no label there, c = label cut by the crop edge, u = can't read it.
"""
import json
import os
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

LABELS = Path(os.environ.get("LABELS_YN") or Path(__file__).resolve().parents[2] / "work/indochine-100k/tick-labels-325c-blind300.json")
NOTES = {"none": None, "cut": "label cut by the crop edge", "unreadable": "unreadable"}

PAGE = r"""<!doctype html><html><head><meta charset="utf-8"><title>Tick labels</title>
<style>
body{font:16px system-ui;margin:16px;background:#f4f4f0;color:#111}
#wrap{position:relative;display:inline-block;border:1px solid #999;background:#fff}
#img{display:block;max-width:calc(100vw - 40px);max-height:70vh}
.mk{position:absolute;background:rgba(220,0,0,.35);pointer-events:none}
#v{left:50%;top:0;bottom:0;width:1px}#h{top:50%;left:0;right:0;height:1px}
input{font:22px ui-monospace,monospace;width:9em;padding:4px}
#bar{margin:10px 0;display:flex;gap:16px;align-items:center;flex-wrap:wrap}
.k{font:13px ui-monospace,monospace;background:#ddd;padding:1px 5px;border-radius:3px}
#msg{color:#a00}
</style></head><body>
<div id="bar"><b id="pos"></b><span id="axis"></span><span id="done"></span></div>
<p style="font-size:26px;margin:6px 0">Does the label say <b id="shown" style="font-family:ui-monospace,monospace"></b> ?</p>
<div id="wrap"><img id="img"><div class="mk" id="v"></div><div class="mk" id="h"></div></div>
<div id="bar">
<input id="t" autocomplete="off" placeholder="15 10">
<span><span class="k">y</span> yes, it says that (<span class="k">Y</span> = yes, and it is a bare grade with no minutes)</span><br>
<span>Not that value? type the print, <span class="k">Enter</span> save (space = g; "23 " = whole grade)</span>
<label><input type="checkbox" id="bare" style="width:auto"> bare grade, no minutes printed (<span class="k">Shift+Enter</span>)</label><span><span class="k">n</span> not that value (then type the print)</span><span><span class="k">x</span> no label at all</span>
<span><span class="k">c</span> cut</span><span><span class="k">u</span> can't read</span>
<span><span class="k">←</span><span class="k">→</span> move</span><span><span class="k">m</span> centre lines</span>
<span id="prev"></span><span id="msg"></span></div>
<p style="max-width:60em;font-size:14px;color:#444">Read the printed label beside the tick nearest the red centre
lines. Some values shown are wrong on purpose: check the print every time, digits and minutes both.</p>
<script>
let S=[],k=0,t0=0;
const $=id=>document.getElementById(id);
async function load(){S=await (await fetch('/state')).json();k=S.findIndex(o=>!o.status);if(k<0)k=0;show();}
function show(){const o=S[k];$('img').src='/img/'+o.i;$('pos').textContent=(k+1)+' / '+S.length;
$('axis').textContent=o.axis;$('shown').textContent=fmt(o.shown,o.axis);$('done').textContent=S.filter(o=>o.status).length+' answered';
$('prev').textContent=o.status?('saved: '+(o.status=='label'?o.text:o.status)):'';$('t').value='';$('bare').checked=false;$('msg').textContent='';
$('t').focus();t0=performance.now();}
function fmt(v,axis){const w=Math.floor(v+1e-9),mm=Math.round((v-w)*100);return w+'G,'+String(mm).padStart(2,'0')+"'";}
function parse(s,axis){if(/^\s*\d+\s+$/.test(s))s=s.trim()+'g';s=s.trim().toLowerCase().replace(/['`’′"]+$/,'').replace(/g\s*[;,]/,'g').trim();let m;
const nd=axis=='longitude'?3:2;
if(m=s.match(/^(\d+)g$/))return{w:+m[1],mm:null};
if(m=s.match(/^(\d+)\s*[g. ,]\s*(\d{1,2})$/)){let mm=m[2].length==1?m[2]+'0':m[2];return{w:+m[1],mm:+mm,nd};}
return null;}
async function save(status,text,bare,yes){const o=S[k];let body={i:o.i,status,secs:(performance.now()-t0)/1000,yes:!!yes};
if(status=='label'){const p=parse(text,o.axis);if(!p){$('msg').textContent='not a label: type 15g10, 15.1 or 15g';return;}
const nd=o.axis=='longitude'?3:2;if(String(p.w).length!=nd){$('msg').textContent='whole grade should have '+nd+' digits';return;}
body.whole=p.w;body.mm=p.mm;body.text=text.trim();body.bare=!!bare&&p.mm===null;}
const r=await fetch('/save',{method:'POST',body:JSON.stringify(body)});if(!r.ok){$('msg').textContent='save failed';return;}
Object.assign(o,{status,text:body.text});if(k<S.length-1)k++;show();}
$('t').addEventListener('keydown',e=>{const v=$('t').value;
if(!v&&(e.key=='y'||e.key=='Y')){e.preventDefault();const o=S[k],w=Math.floor(o.shown+1e-9),mm=Math.round((o.shown-w)*100);
if(e.key=='Y'&&mm){$('msg').textContent='Y is only for a whole grade shown (minutes 00)';return;}
save('label',e.key=='Y'?w+'g':w+'g'+String(mm).padStart(2,'0'),e.key=='Y',true);}
else if(e.key=='Enter'){e.preventDefault();save('label',v,e.shiftKey||$('bare').checked);}
else if(!v&&e.key=='n'){e.preventDefault();$('msg').textContent='not that value: type what the print says, then Enter (x = no label at all)';}
else if(!v&&e.key=='x'){e.preventDefault();save('none');}
else if(!v&&e.key=='c'){e.preventDefault();save('cut');}
else if(!v&&e.key=='u'){e.preventDefault();save('unreadable');}
else if(!v&&e.key=='m'){e.preventDefault();for(const id of['v','h'])$(id).hidden=!$(id).hidden;}
else if(!v&&e.key=='ArrowLeft'&&k>0){k--;show();}
else if(!v&&e.key=='ArrowRight'&&k<S.length-1){k++;show();}});
load();
</script></body></html>"""


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, body, ctype):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        data = json.loads(LABELS.read_text())
        if self.path == "/":
            return self.send(200, PAGE.encode(), "text/html; charset=utf-8")
        if self.path == "/state":  # index, axis and own answer only: no target, no file name
            st = [{"i": o["i"], "axis": o["axis"], "shown": o["shown"], "status": o.get("status"), "text": o.get("text")} for o in data]
            return self.send(200, json.dumps(st).encode(), "application/json")
        if self.path.startswith("/img/"):
            i = int(self.path[5:])
            return self.send(200, (CROPS / data[i]["crop"]).read_bytes(), "image/png")
        self.send(404, b"", "text/plain")

    def do_POST(self):
        b = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        data = json.loads(LABELS.read_text())
        o = data[int(b["i"])]
        st = b["status"]
        if st not in ("label", *NOTES):
            return self.send(400, b"", "text/plain")
        o["status"], o["secs"], o["at"] = st, round(float(b["secs"]), 1), time.strftime("%Y-%m-%dT%H:%M:%S")
        o.pop("note", None)
        o["yes"] = bool(b.get("yes"))  # answered y (agreed with the value shown) rather than typed
        if st == "label":
            o["text"] = b["text"]
            if b["mm"] is None:
                o["label"] = float(b["whole"])
                if b.get("bare"):  # only when the labeller marks it: a bare 24g is also how 24G,00' is typed
                    o["note"] = "whole grade only, no minutes printed"
            else:
                o["label"] = round(b["whole"] + b["mm"] / 100, 2)
        else:
            o["label"], o["text"] = None, None
            if NOTES[st]:
                o["note"] = NOTES[st]
        tmp = LABELS.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, indent=1))
        os.replace(tmp, LABELS)
        self.send(200, b"{}", "application/json")


if __name__ == "__main__":
    CROPS = Path(sys.argv[1]) / "crops"
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 8794
    print(f"http://localhost:{port}  ({LABELS.name})")
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
