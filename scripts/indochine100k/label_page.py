"""Local blind labelling page for tick-labels-blind300.json. No network beyond localhost.

python3 label_page.py <tick-harvest-all dir> [port] [2|3|325|325b]  (default port 8794; open http://localhost:8794; the third
argument picks the gate's label file; 325b = series-325 gate B, crops dir work/indochine-100k/tick-325b; 325c = gate C typed pass, crops dir
work/indochine-100k/tick-325c)

The page shows one crop at a time by its index, and the axis. It never sends the target, the file
name, the sheet or any reader output to the browser. Every answer is written to the label file at
once (atomic replace), so you can stop and resume. Seconds per crop are logged.

Answers: the printed label beside the tick nearest the middle of the crop, typed as 15g10, 15.10,
15 10 or 15.1; 15g is a whole grade. The page sets the note "whole grade only, no minutes printed"
ONLY when you mark it: tick the box (or press Shift+Enter) when the label shows a grade with no
minutes at all (not even ,00'). A label printed 24G,00' is typed 24g00 or 24g with the box clear.
Minutes only (no grade printed): type " 4" or " 40" (leading space), 40' or '40. A trailing space after the grade alone ("14 ") also marks a bare grade
(added 2026-12-03, gate C addendum); 14 0 is 14G,00'. The typed text is now kept as typed.
Keys: n = no label there, c = label cut by the crop edge, u = can't read it.
"""
import json
import os
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

LABELS = Path(__file__).resolve().parents[2] / "work/indochine-100k" / (
    {"2": "tick-labels-blind300-2.json", "3": "tick-labels-blind300-3.json", "325": "tick-labels-325-blind300.json", "325b": "tick-labels-325b-blind300.json", "325c": "tick-labels-325c-typed.json"}.get(
        sys.argv[3] if len(sys.argv) > 3 else "", "tick-labels-blind300.json"))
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
<div id="wrap"><img id="img"><div class="mk" id="v"></div><div class="mk" id="h"></div></div>
<div id="bar">
<input id="t" autocomplete="off" placeholder="15 10">
<span><span class="k">Enter</span> save (space = g; "23 " = whole grade)</span>
<label><input type="checkbox" id="bare" style="width:auto"> bare grade, no minutes printed (<span class="k">Shift+Enter</span>)</label><span><span class="k">n</span> no label</span>
<span><span class="k">c</span> cut</span><span>" 4" (leading space) or 40' = minutes only</span><span>"14 " (space) = bare grade; 14 0 = 14G,00'</span><span><span class="k">u</span> can't read</span>
<span><span class="k">←</span><span class="k">→</span> move</span><span><span class="k">m</span> centre lines</span>
<span id="prev"></span><span id="msg"></span></div>
<p style="max-width:60em;font-size:14px;color:#444">Type the printed label beside the tick nearest the
red centre lines. The page does not know or show the expected value.</p>
<script>
let S=[],k=0,t0=0;
const $=id=>document.getElementById(id);
async function load(){S=await (await fetch('/state')).json();k=S.findIndex(o=>!o.status);if(k<0)k=0;show();}
function show(){const o=S[k];$('img').src='/img/'+o.i;$('pos').textContent=(k+1)+' / '+S.length;
$('axis').textContent=o.axis=='longitude'?'LONGITUDE · 3 digits (1xx) · label on the top or bottom edge':'LATITUDE · 2 digits · label on the left or right edge';$('axis').style.cssText='font-size:20px;font-weight:bold;padding:2px 10px;border-radius:4px;color:#fff;background:'+(o.axis=='longitude'?'#1d4ed8':'#b45309');$('done').textContent=S.filter(o=>o.status).length+' answered';
$('prev').textContent=o.status?('saved: '+(o.status=='label'||o.status=='minutes'?o.text:o.status)):'';$('t').value='';$('bare').checked=false;$('msg').textContent='';
$('t').focus();t0=performance.now();}
function parse(s,axis){if(/^\s*\d+\s+$/.test(s))s=s.trim()+'g';s=s.trim().toLowerCase().replace(/['`’′"]+$/,'').replace(/g\s*[;,]/,'g').trim();let m;
const nd=axis=='longitude'?3:2;
if(m=s.match(/^(\d+)g$/))return{w:+m[1],mm:null};
if(m=s.match(/^(\d+)\s*[g. ,]\s*(\d{1,2})$/)){let mm=m[2].length==1?m[2]+'0':m[2];return{w:+m[1],mm:+mm,nd};}
return null;}
async function save(status,text,bare){const o=S[k];let body={i:o.i,status,secs:(performance.now()-t0)/1000};
const mo=status=='label'&&text.match(/^\s*['`’′]\s*(\d{2})\s*$|^\s*(\d{2})\s*['`’′]+\s*$|^ +(\d{1,2})\s*$/);
if(mo){status='minutes';body.status='minutes';let mn=mo[1]||mo[2]||mo[3];if(mn.length==1)mn+='0';body.minutes=+mn;body.text=text;}
else{if(status=='label'&&/^\s*\d+\s+$/.test(text))bare=true;
if(status=='label'){const p=parse(text,o.axis);if(!p){$('msg').textContent='not a label: type 15g10, 15.1 or 15g';return;}
const nd=o.axis=='longitude'?3:2;if(String(p.w).length!=nd){$('msg').textContent='whole grade should have '+nd+' digits';return;}
body.whole=p.w;body.mm=p.mm;body.text=text;body.bare=!!bare&&p.mm===null;}}
const r=await fetch('/save',{method:'POST',body:JSON.stringify(body)});if(!r.ok){$('msg').textContent='save failed';return;}
Object.assign(o,{status,text:body.text});if(k<S.length-1)k++;show();}
$('t').addEventListener('keydown',e=>{const v=$('t').value;
if(e.key=='Enter'){e.preventDefault();save('label',v,e.shiftKey||$('bare').checked);}
else if(!v&&e.key=='n'){e.preventDefault();save('none');}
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
            st = [{"i": o["i"], "axis": o["axis"], "status": o.get("status"), "text": o.get("text")} for o in data]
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
        if st not in ("label", "minutes", *NOTES):
            return self.send(400, b"", "text/plain")
        o["status"], o["secs"], o["at"] = st, round(float(b["secs"]), 1), time.strftime("%Y-%m-%dT%H:%M:%S")
        o.pop("note", None)
        if st == "minutes":  # minutes printed with no grade (e.g. 40'): kept, but not scored (as cut in gates A and B)
            o["text"], o["label"], o["minutes"] = b["text"], None, int(b["minutes"])
            o["note"] = "minutes only, no grade printed"
        elif st == "label":
            o["text"] = b["text"]
            if b["mm"] is None:
                o["label"] = float(b["whole"])
                if b.get("bare"):  # only when the labeller marks it: a bare 24g is also how 24G,00' is typed
                    o["note"] = "whole grade only, no minutes printed"
            else:
                o["label"] = round(b["whole"] + b["mm"] / 100, 2)
        else:
            o["label"], o["text"] = None, None
            o.pop("minutes", None)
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
