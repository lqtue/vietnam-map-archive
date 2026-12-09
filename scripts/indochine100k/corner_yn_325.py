#!/usr/bin/env python3
"""1st-edition frame-corner audit: the yes/no page. Rule: docs/research/corner-audit-325.md. Modelled on l7014_gates/edge_yn.py.
Run from the repo root with the OCR venv python; data in git-ignored work/indochine-100k/corner-audit-325/.
  python3 scripts/indochine100k/corner_yn_325.py draw          -> yn/items.json + yn/plants.json (once; needs audit.json) + yn/crops/<i>.png
  python3 scripts/indochine100k/corner_yn_325.py page [port]   -> http://localhost:8822 ; answers -> yn/answers.json
  python3 scripts/indochine100k/corner_yn_325.py score         -> prints; writes yn/score.json
Keys: y = the red cross is on the centre of the crossing of the map's own edge lines; n = no, then click the right spot and press Enter
(Esc cancels); s = can't tell; z = undo; left/right = move between items.
The cross sits on the finder's corner where the finder answered, on the live mask corner where it refused. The browser gets the item
number, the corner name, the crop and the cross position. Never the sheet, where the cross came from, or the plant list."""
import hashlib, json, math, os, random, statistics, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
D = ROOT / "work/indochine-100k/corner-audit-325"
NAME = os.environ.get("CORNER_AUDIT_NAME", "audit")      # a trial run uses audit-dev.json and its own folder yn-audit-dev
Y = D / ("yn" if NAME == "audit" else "yn-" + NAME)
ITEMS, PLANTS, ANSWERS, SCORE, CROPS = Y / "items.json", Y / "plants.json", Y / "answers.json", Y / "score.json", Y / "crops"
SRC = D / "crops"
SEED_WIN, SEED_PLANT, FRAC = 20261209, 20261210, 0.10
S, WIN, JIT = 600, 200, 40            # source window, shown window, off-centre jitter (px)
PLANT_LO, PLANT_HI = 6.0, 15.0        # a plant sits this many px from the corner it replaces
PORT = int(os.environ.get("CORNER_YN_PORT", 8822))


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def window(rng, x, y, x0, y0):
    """A WIN px window inside the 600 px source crop that holds the point (x, y) (full-image px), cut off-centre."""
    cx, cy = x - x0, y - y0
    ox = min(max(0, round(cx) - WIN // 2 + rng.randint(-JIT, JIT)), S - WIN)
    oy = min(max(0, round(cy) - WIN // 2 + rng.randint(-JIT, JIT)), S - WIN)
    return ox, oy, cx - ox, cy - oy


def draw():
    from PIL import Image
    if ITEMS.exists() or ANSWERS.exists():
        sys.exit("items or answers exist; the draw is made once")
    rows = json.loads((D / f"{NAME}.json").read_text())
    flagged = [r for r in rows if (not r["ok"]) or r["d_px"] > float(os.environ.get("CORNER_YN_MIN", 3.0))]   # the side-finder page sets CORNER_YN_MIN=-1 (its rows are already chosen)
    rng = random.Random(SEED_WIN)
    items = []
    for r in flagged:
        x, y = r["new"] if r["ok"] else r["live"]
        x0, y0 = json.loads((SRC / f"{r['sid']}_{r['c']}.json").read_text())
        ox, oy, sx, sy = window(rng, x, y, x0, y0)
        items.append(dict(sheet=r["sid"], corner=r["c"], src="finder" if r["ok"] else "live", kind=r.get("kind", "finder" if r["ok"] else "live"),
                          prio=r.get("prio"), live=r["live"], shown_full=[x, y], x0=x0 + ox, y0=y0 + oy, shown=[sx, sy], plant=False))
    pr = random.Random(SEED_PLANT)
    plants = []
    for idx in sorted(pr.sample(range(len(items)), round(FRAC * len(items)))):
        r = items[idx]
        x, y = r["shown_full"]
        sid, c_ = r["sheet"], r["corner"]
        x0, y0 = json.loads((SRC / f"{sid}_{c_}.json").read_text())
        for _ in range(50):
            ox, oy, _, _ = window(pr, x, y, x0, y0)
            d, a = pr.uniform(PLANT_LO, PLANT_HI), pr.uniform(0, 2 * math.pi)
            sx, sy = x + d * math.cos(a) - (x0 + ox), y + d * math.sin(a) - (y0 + oy)
            if 20 < sx < WIN - 20 and 20 < sy < WIN - 20:
                break
        plants.append({**r, "plant": True, "x0": x0 + ox, "y0": y0 + oy, "shown": [sx, sy], "off_px": d})
    if any(w["prio"] is not None for w in items):
        # union page: real items in order of seam size (biggest first); each plant lands 8-40 places after the item it copies
        items.sort(key=lambda w: -w["prio"])
        pos = {(w["sheet"], w["corner"]): i for i, w in enumerate(items)}
        for w in items:
            w["_k"] = float(pos[(w["sheet"], w["corner"])])
        for w in plants:
            w["_k"] = pos[(w["sheet"], w["corner"])] + pr.uniform(8, 40)
        items = sorted(items + plants, key=lambda w: w["_k"])
        for w in items:
            w.pop("_k")
    else:
        items += plants
        rng.shuffle(items)
    CROPS.mkdir(parents=True, exist_ok=True)
    cache = {}
    for n, w in enumerate(items):
        w["n"] = n
        w["shown"] = [round(v, 1) for v in w["shown"]]
        key = (w["sheet"], w["corner"])
        if key not in cache:
            cache = {key: Image.open(SRC / f"{w['sheet']}_{w['corner']}.png").convert("RGB")}
        x0, y0 = json.loads((SRC / f"{w['sheet']}_{w['corner']}.json").read_text())
        im = cache[key].crop((w["x0"] - x0, w["y0"] - y0, w["x0"] - x0 + WIN, w["y0"] - y0 + WIN))
        im.save(CROPS / f"{n}.png")
    ITEMS.write_text(json.dumps({"seed": SEED_WIN, "seed_plant": SEED_PLANT, "size": WIN, "audit_sha256": sha(D / f"{NAME}.json"), "items": items}, indent=1))
    PLANTS.write_text(json.dumps({"planted": [{"n": w["n"], "sheet": w["sheet"], "corner": w["corner"], "off_px": w["off_px"]} for w in items if w["plant"]]}, indent=1))
    print(len(items), "items,", len(plants), "plants,", sum(1 for w in items if not w["plant"] and w["src"] == "finder"), "finder-shown,",
          sum(1 for w in items if not w["plant"] and w["src"] == "live"), "live-shown")


PAGE = r"""<!doctype html><html><head><meta charset="utf-8"><title>Frame corners yes/no</title><style>
body{font:16px system-ui;margin:16px;background:#f4f4f0;color:#111}#bar{margin:8px 0;display:flex;gap:16px;flex-wrap:wrap;align-items:baseline}
#wrap{position:relative;display:inline-block;border:1px solid #999;line-height:0}#img{display:block;width:800px;height:800px;image-rendering:pixelated}
.mk{position:absolute;pointer-events:none}.red{background:rgba(220,0,0,.85)}.grn{background:rgba(0,150,0,.95)}
.k{font:13px ui-monospace,monospace;background:#ddd;padding:1px 5px;border-radius:3px}#c{font-size:22px;font-weight:bold}</style></head><body>
<div id="bar"><b id="pos"></b><span id="c"></span><span id="done"></span><span id="prev"></span><span id="msg" style="color:#a00;font-weight:bold"></span></div>
<div id="wrap"><img id="img" draggable="false"><div class="mk red" id="rv"></div><div class="mk red" id="rh"></div><div class="mk grn" id="gv"></div><div class="mk grn" id="gh"></div></div>
<div id="bar"><span><span class="k">y</span> the red cross is on the <b>crossing of the centres of the map's own edge lines</b></span>
<span><span class="k">n</span> no: click the right spot, then <span class="k">Enter</span> saves (<span class="k">Esc</span> cancels)</span><span><span class="k">s</span> can't tell</span>
<span><span class="k">z</span> undo</span><span><span class="k">&larr;</span><span class="k">&rarr;</span> move</span></div>
<script>
const Z=4;let S=[],k=0,t0=0,click=null,mode='view';const $=i=>document.getElementById(i);
async function load(){S=await(await fetch('/state')).json();k=S.findIndex(o=>!o.a);if(k<0)k=0;show()}
function put(el,l,t,w,h){el.style.left=l+'px';el.style.top=t+'px';el.style.width=w+'px';el.style.height=h+'px';el.style.display='block'}
function marks(){const o=S[k];['rv','rh','gv','gh'].forEach(i=>$(i).style.display='none');if(!o)return;
 if(!click){put($('rv'),o.x*Z,o.y*Z-250,1,501);put($('rh'),o.x*Z-250,o.y*Z,501,1)}
 else{put($('gv'),click[0]*Z,click[1]*Z-150,1,301);put($('gh'),click[0]*Z-150,click[1]*Z,301,1)}}
function show(){const o=S[k];mode='view';click=null;$('msg').textContent='';
 $('pos').textContent=(k+1)+' / '+S.length;$('c').textContent=o.corner+' corner';$('done').textContent=S.filter(o=>o.a).length+' answered';
 $('prev').textContent=o.a?'saved: '+o.a:'';$('img').onload=marks;$('img').src='/img/'+o.i;t0=performance.now();marks()}
async function post(a,x,y){const o=S[k];const b={n:o.n,a:a,ms:Math.round(performance.now()-t0)};if(x!=null){b.x=x;b.y=y}
 await fetch('/ans',{method:'POST',body:JSON.stringify(b)});return o}
async function put_(a,x,y){const o=await post(a,x,y);o.a=a;if(k<S.length-1)k++;show()}
$('wrap').addEventListener('click',e=>{if(mode!='click')return;const r=$('img').getBoundingClientRect();click=[(e.clientX-r.left)/Z,(e.clientY-r.top)/Z];marks()});
document.onkeydown=e=>{if(mode=='click'){if(e.key=='Enter'){if(!click){$('msg').textContent='click the spot first';return}put_('n',Math.round(click[0]*10)/10,Math.round(click[1]*10)/10)}
  else if(e.key=='Escape'){mode='view';click=null;$('msg').textContent='';marks()}return}
 if(e.key=='y')put_('y');else if(e.key=='s')put_('s');
 else if(e.key=='n'){mode='click';click=null;$('msg').textContent='click the right spot, then Enter (Esc cancels)';marks()}
 else if(e.key=='z'){k=Math.max(0,k-1);S[k].a=null;post(null);show()}
 else if(e.key=='ArrowRight'&&k<S.length-1){k++;show()}else if(e.key=='ArrowLeft'&&k>0){k--;show()}};
load()</script></body></html>"""


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, body, ctype):
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Cache-Control", "no-store")
        self.end_headers(); self.wfile.write(body)

    def do_GET(self):
        items = json.loads(ITEMS.read_text())["items"]
        ans = json.loads(ANSWERS.read_text()) if ANSWERS.exists() else {}
        if self.path == "/":
            return self.send(200, PAGE.encode(), "text/html; charset=utf-8")
        if self.path == "/state":     # item, crop index, corner name, cross, answered: nothing else
            return self.send(200, json.dumps([{"n": w["n"], "i": w["n"], "corner": w["corner"], "x": w["shown"][0], "y": w["shown"][1],
                                               "a": (ans.get(str(w["n"])) or {}).get("answer")} for w in items]).encode(), "application/json")
        if self.path.startswith("/img/") and self.path[5:].isdigit():
            f = CROPS / f"{int(self.path[5:])}.png"
            if f.exists():
                return self.send(200, f.read_bytes(), "image/png")
        self.send(404, b"", "text/plain")

    def do_POST(self):
        b = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        ans = json.loads(ANSWERS.read_text()) if ANSWERS.exists() else {}
        key = str(int(b["n"]))
        if b["a"] is None:
            ans.pop(key, None)
        elif b["a"] in ("y", "n", "s"):
            if b["a"] == "n" and b.get("x") is None:
                return self.send(400, b"", "text/plain")
            ans[key] = {"answer": b["a"], "ms": int(b["ms"]), "at": time.strftime("%Y-%m-%dT%H:%M:%S"),
                        **({"x": b["x"], "y": b["y"]} if b["a"] == "n" else {})}
        else:
            return self.send(400, b"", "text/plain")
        tmp = ANSWERS.with_suffix(".tmp"); tmp.write_text(json.dumps(ans, indent=1)); os.replace(tmp, ANSWERS)
        self.send(200, b"{}", "application/json")


def score():
    meta = json.loads(ITEMS.read_text()); ans = json.loads(ANSWERS.read_text())
    if sha(D / f"{NAME}.json") != meta["audit_sha256"]:
        sys.exit("audit.json changed since the items were drawn")
    plants = [w for w in meta["items"] if w["plant"]]
    pa = sum((ans.get(str(w["n"])) or {}).get("answer") == "y" for w in plants)
    rows = {k: {"y": 0, "n": 0, "s": 0, "none": 0, "miss_px": []} for k in sorted({w.get("kind", w["src"]) for w in meta["items"] if not w["plant"]})}
    for w in meta["items"]:
        if w["plant"]:
            continue
        a = ans.get(str(w["n"])); r = rows[w.get("kind", w["src"])]
        if not a:
            r["none"] += 1; continue
        r[a["answer"]] += 1
        if a["answer"] == "n":
            r["miss_px"].append(math.dist((w["x0"] + a["x"], w["y0"] + a["y"]), w["shown_full"]))
    out = {"plants": len(plants), "plants_accepted_y": pa, "plants_caught_n": sum((ans.get(str(w["n"])) or {}).get("answer") == "n" for w in plants),
           "verdict": "no result: a plant was accepted (house rule); numbers are description only" if pa else "scored",
           "shown_by_kind": {k: {kk: vv for kk, vv in v.items() if kk != "miss_px"} for k, v in rows.items()},
           "ms_per_item": {"median": statistics.median(ms), "p90": sorted(ms)[int(0.9 * (len(ms) - 1))]} if (ms := [a["ms"] for a in ans.values() if "ms" in a]) else None,
           "no_click_distance_px": {k: ({"median": statistics.median(v["miss_px"]), "max": max(v["miss_px"])} if v["miss_px"] else None) for k, v in rows.items()}}
    SCORE.write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "page":
        port = int(sys.argv[2]) if len(sys.argv) > 2 else PORT
        print(f"http://localhost:{port}"); ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
    else:
        {"draw": draw, "score": score}[cmd]()
