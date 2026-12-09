#!/usr/bin/env python3
"""Corner finder v2, fresh test on the 1:25,000: the yes/no page. Rule: docs/research/corner-finder-v2.md. Page and keys as the corner audit's
(corner_yn_325.py): a long red cross (arms +-250 px in the 800 px view) on v2's corner, 4x zoom of a 200 px window cut off-centre.
  python3 scripts/indochine100k/corner_yn_v2.py draw          -> work/indochine-25k/corner-v2/yn/{items,plants}.json + crops/ (from the cached strips: no fetch)
  python3 scripts/indochine100k/corner_yn_v2.py page [port]   -> http://localhost:8825 ; answers -> yn/answers.json   (CORNER_V2_DIR=<dir> CORNER_V2_RUN=<run json> for a trial copy)
  python3 scripts/indochine100k/corner_yn_v2.py score         -> the six marks of the rule; writes yn/score.json
Keys: y = the red cross is on the centre of the crossing of the map's own edge lines; n = no, then click the right spot and press Enter (Esc cancels);
s = can't tell; z = undo; left/right = move between items. The browser gets the item number, the corner name, the crop and the cross position, nothing else."""
import hashlib, json, math, os, random, statistics, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
V2 = ROOT / "work/indochine-25k/corner-v2"
Y = Path(os.environ["CORNER_V2_DIR"]) if os.environ.get("CORNER_V2_DIR") else V2 / "yn"
RUN = Path(os.environ["CORNER_V2_RUN"]) if os.environ.get("CORNER_V2_RUN") else V2 / "run-test.json"   # a trial copy uses its own run file and folder
ITEMS, PLANTS, ANSWERS, SCORE, CROPS = Y / "items.json", Y / "plants.json", Y / "answers.json", Y / "score.json", Y / "crops"
SEED_WIN, SEED_PLANT, FRAC = 20261211, 20261212, 0.10
WIN, JIT = 200, 30
PLANT_LO, PLANT_HI = 6.0, 15.0
PORT = int(os.environ.get("CORNER_YN_PORT", 8825))


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def strip_for(sid, corner):
    """The horizontal strip (top for N corners, bottom for S) with its origin: the window is cut from it."""
    side = "top" if corner[0] == "N" else "bottom"
    f = V2 / "strips" / f"{sid}_{side}.png"
    return f, json.loads(f.with_suffix(".json").read_text())


def window(rng, x, y, x0, y0, sw, sh):
    """A WIN px window inside the strip (origin x0, y0; size sw x sh) that holds the point (x, y), cut off-centre. Returns (wx, wy) in full-image px."""
    wx = min(max(x0, round(x - WIN / 2 + rng.randint(-JIT, JIT))), x0 + sw - WIN)
    wy = min(max(y0, round(y - WIN / 2 + rng.randint(-JIT, JIT))), y0 + sh - WIN)
    return wx, wy


def draw():
    from PIL import Image
    if ITEMS.exists() or ANSWERS.exists():
        sys.exit("items or answers exist; the draw is made once")
    run = json.loads(RUN.read_text())
    rng = random.Random(SEED_WIN)
    items = []
    for sid, r in sorted(run["sheets"].items()):
        for c_, cr in sorted(r["corners"].items()):
            if not cr["ok"]:
                continue
            f, (x0, y0) = strip_for(sid, c_)
            im = Image.open(f)
            x, y = cr["xy"]
            wx, wy = window(rng, x, y, x0, y0, im.size[0], im.size[1])
            items.append(dict(sheet=sid, corner=c_, shown_full=[x, y], x0=wx, y0=wy, shown=[x - wx, y - wy], plant=False))
    rng.shuffle(items)
    pr = random.Random(SEED_PLANT)
    plants = []
    for idx in sorted(pr.sample(range(len(items)), round(FRAC * len(items)))):
        r = items[idx]
        x, y = r["shown_full"]
        f, (x0, y0) = strip_for(r["sheet"], r["corner"])
        im = Image.open(f)
        for _ in range(100):
            wx, wy = window(pr, x, y, x0, y0, im.size[0], im.size[1])
            d, a = pr.uniform(PLANT_LO, PLANT_HI), pr.uniform(0, 2 * math.pi)
            sx, sy = x + d * math.cos(a) - wx, y + d * math.sin(a) - wy
            if 20 < sx < WIN - 20 and 20 < sy < WIN - 20:
                break
        plants.append({**r, "plant": True, "x0": wx, "y0": wy, "shown": [sx, sy], "off_px": d, "_k": idx + pr.uniform(8, 40)})
    for k, w in enumerate(items):
        w["_k"] = float(k)
    items = sorted(items + plants, key=lambda w: w["_k"])
    CROPS.mkdir(parents=True, exist_ok=True)
    cache = {}
    for n, w in enumerate(items):
        w.pop("_k"); w["n"] = n; w["shown"] = [round(v, 1) for v in w["shown"]]
        f, (x0, y0) = strip_for(w["sheet"], w["corner"])
        if f not in cache:
            cache = {f: Image.open(f).convert("RGB")}
        cache[f].crop((w["x0"] - x0, w["y0"] - y0, w["x0"] - x0 + WIN, w["y0"] - y0 + WIN)).save(CROPS / f"{n}.png")
    ITEMS.write_text(json.dumps({"seed": SEED_WIN, "seed_plant": SEED_PLANT, "size": WIN, "run_sha256": sha(RUN), "items": items}, indent=1))
    PLANTS.write_text(json.dumps({"planted": [{"n": w["n"], "sheet": w["sheet"], "corner": w["corner"], "off_px": w["off_px"]} for w in items if w["plant"]]}, indent=1))
    print(len(items), "items,", len(plants), "plants,", len(items) - len(plants), "real corners")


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
    """The six marks of the rule (docs/research/corner-finder-v2.md)."""
    meta = json.loads(ITEMS.read_text()); ans = json.loads(ANSWERS.read_text()); run = json.loads(RUN.read_text())
    if sha(RUN) != meta["run_sha256"]:
        sys.exit("run-test.json changed since the items were drawn")
    plants = [w for w in meta["items"] if w["plant"]]
    pa = sum((ans.get(str(w["n"])) or {}).get("answer") == "y" for w in plants)
    real = [w for w in meta["items"] if not w["plant"]]
    cnt = {"y": 0, "n": 0, "s": 0, "none": 0}; dist = []
    for w in real:
        a = ans.get(str(w["n"]))
        if not a:
            cnt["none"] += 1; continue
        cnt[a["answer"]] += 1
        if a["answer"] == "y":
            dist.append(0.0)
        elif a["answer"] == "n":
            dist.append(math.dist((w["x0"] + a["x"], w["y0"] + a["y"]), w["shown_full"]))
    n_corners = sum(len(r["corners"]) for r in run["sheets"].values())
    n_ans = sum(1 for r in run["sheets"].values() for c in r["corners"].values() if c["ok"])
    halves = [c["half"] for r in run["sheets"].values() for c in r["corners"].values() if c["ok"] and c.get("half") is not None]
    done = cnt["y"] + cnt["n"] + cnt["s"]
    marks = {
        "1_coverage_at_least_80pct": (n_ans / n_corners if n_corners else 0, n_ans / n_corners >= 0.80 if n_corners else False),
        "2_y_share_at_least_85pct": (cnt["y"] / done if done else 0, done > 0 and cnt["y"] / done >= 0.85),
        "3_median_at_most_1.5px": (statistics.median(dist) if dist else None, bool(dist) and statistics.median(dist) <= 1.5),
        "4_none_above_6px": (max(dist) if dist else None, bool(dist) and max(dist) <= 6.0),
        "5_split_half_median_le_1_none_above_3": ((statistics.median(halves), max(halves)) if halves else None, bool(halves) and statistics.median(halves) <= 1.0 and max(halves) <= 3.0),
        "6_no_plant_accepted": (pa, pa == 0),
    }
    ms = [a["ms"] for a in ans.values() if "ms" in a]
    out = {"corners_drawn": n_corners, "corners_answered_by_v2": n_ans, "real_items": len(real), "tue_answers": cnt, "plants": len(plants), "plants_accepted_y": pa,
           "plants_caught_n": sum((ans.get(str(w["n"])) or {}).get("answer") == "n" for w in plants),
           "verdict": "no result: a plant was accepted (house rule)" if pa else ("all six marks pass" if all(v[1] for v in marks.values()) and not cnt["none"] else "a mark fails or the sitting is unfinished"),
           "marks": {k: {"value": v[0], "pass": v[1]} for k, v in marks.items()},
           "n_miss_px": sorted(round(d, 1) for d in dist if d > 0),
           "ms_per_item": {"median": statistics.median(ms), "p90": sorted(ms)[int(0.9 * (len(ms) - 1))], "total_min": round(sum(ms) / 60000, 1)} if ms else None}
    SCORE.write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "page":
        port = int(sys.argv[2]) if len(sys.argv) > 2 else PORT
        print(f"http://localhost:{port}"); ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
    else:
        {"draw": draw, "score": score}[cmd]()
