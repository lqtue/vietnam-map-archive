#!/usr/bin/env python3
"""L7014 step (a'), yes/no page (docs/research/l7014-gates.md, Amendment 3). Reuses the windows and crops of corner_clicks.py.
Run from the worktree root; data in git-ignored work/l7014-gates/.
  python3 scripts/l7014_gates/corner_yn.py draw      -> clicks-yn-draw.json + clicks-yn-plants.json (once)
  python3 scripts/l7014_gates/corner_yn.py crops     -> the 10 plant crops (clicks/crops/114.png ...); the others exist
  python3 scripts/l7014_gates/corner_yn.py page [port]   -> http://localhost:8818 ; answers -> clicks-yn-answers.json
  python3 scripts/l7014_gates/corner_yn.py score     -> prints; writes clicks-yn-score.json
Keys: y = crosshair on the centre of the frame-line corner; n = no, click the centre, Enter saves; s = can't tell; z = undo; left/right move.
The browser gets the item number, corner name, crosshair position and whether answered. Never the sheet, the finder, the truth or the plant list."""
import hashlib, json, math, os, random, statistics, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

W = Path("work/l7014-gates")
SRC = W / "clicks-draw.json"
DRAW, PLANTS, ANSWERS, SCORE = W / "clicks-yn-draw.json", W / "clicks-yn-plants.json", W / "clicks-yn-answers.json", W / "clicks-yn-score.json"
CROPS = W / "clicks" / "crops"
SEED, FRAC, S, JIT, PLANT_M = 20261219, 0.10, 480, 140, 60
K = ("NW", "NE", "SE", "SW")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def draw():
    if DRAW.exists():
        sys.exit(f"{DRAW.name} exists; the draw is made once")
    if ANSWERS.exists():
        sys.exit("answers exist")
    src = json.loads(SRC.read_text())
    F = json.loads((W / "finder.json").read_text()); T = json.loads((W / "truth.json").read_text())
    rng = random.Random(SEED)
    items = [dict(w) for w in src["windows"]]
    repeated = {(w["sheet"], w["corner"]) for w in items if w.get("repeat")}
    pool = sorted((s, c) for s in src["sheets"] for c in K if (s, c) not in repeated)
    n_plant = round(FRAC * len(src["sheets"]) * 4)
    plants = []
    for k, (s, c) in enumerate(rng.sample(pool, n_plant)):
        f = F[s]; x, y = f["corners"][c]["px"]; mpp = T[s]["mpp"]
        w = {"sheet": s, "corner": c, "plant": True, "i": len(src["windows"]) + k,
             "x0": min(max(0, round(x) - S // 2 + rng.randint(-JIT, JIT)), f["W"] - S),
             "y0": min(max(0, round(y) - S // 2 + rng.randint(-JIT, JIT)), f["H"] - S)}
        d = rng.uniform(max(7.5, PLANT_M / mpp), 15); a = rng.uniform(0, 2 * math.pi)
        w["off_px"], w["off_m"] = d, d * mpp
        w["shown"] = [x + d * math.cos(a) - w["x0"], y + d * math.sin(a) - w["y0"]]
        assert w["off_m"] > 50 and all(0 < v < S for v in w["shown"])
        items.append(w); plants.append({k_: w[k_] for k_ in ("i", "sheet", "corner", "off_px", "off_m")})
    rng.shuffle(items)
    for n, w in enumerate(items):
        w["n"] = n
        if not w.get("plant"):
            x, y = F[w["sheet"]]["corners"][w["corner"]]["px"]; w["shown"] = [x - w["x0"], y - w["y0"]]
    for w in items:
        w["shown"] = [round(v, 1) for v in w["shown"]]
    DRAW.write_text(json.dumps({"seed": SEED, "size": S, "plant_min_m": PLANT_M, "script_sha256": sha(__file__), "clicks_draw_sha256": sha(SRC),
                                "finder_sha256": sha(W / "finder.json"), "truth_sha256": sha(W / "truth.json"), "items": items}, indent=1))
    PLANTS.write_text(json.dumps({"seed": SEED, "planted": plants}, indent=1))
    print(len(items), "items;", len(plants), "plants; offsets m:", sorted(round(p["off_m"]) for p in plants))


def crops():
    import numpy as np
    from osgeo import gdal
    from PIL import Image
    gdal.UseExceptions()
    CROPS.mkdir(parents=True, exist_ok=True)
    for w in json.loads(DRAW.read_text())["items"]:
        p = CROPS / f"{w['i']}.png"
        if p.exists():
            continue
        a = gdal.Open(str(W / "pdf" / f"{w['sheet']}.pdf")).ReadAsArray(w["x0"], w["y0"], S, S)
        Image.fromarray(np.moveaxis(a[:3], 0, -1).astype("uint8")).save(p)
    print(len(list(CROPS.glob("*.png"))), "crops")


PAGE = r"""<!doctype html><html><head><meta charset="utf-8"><title>Corners yes/no</title><style>
body{font:16px system-ui;margin:16px;background:#f4f4f0;color:#111}#bar{margin:8px 0;display:flex;gap:16px;flex-wrap:wrap;align-items:baseline}
#wrap{position:relative;display:inline-block;border:1px solid #999;line-height:0}#img{display:block;width:960px;height:960px;image-rendering:pixelated}
.mk{position:absolute;pointer-events:none}.red{background:rgba(220,0,0,.85)}.grn{background:rgba(0,140,0,.9)}
.k{font:13px ui-monospace,monospace;background:#ddd;padding:1px 5px;border-radius:3px}#c{font-size:22px;font-weight:bold}</style></head><body>
<div id="bar"><b id="pos"></b><span id="c"></span><span id="done"></span><span id="prev"></span><span id="msg" style="color:#a00;font-weight:bold"></span></div>
<div id="wrap"><img id="img" draggable="false"><div class="mk red" id="rv"></div><div class="mk red" id="rh"></div><div class="mk grn" id="gv"></div><div class="mk grn" id="gh"></div></div>
<div id="bar"><span><span class="k">y</span> the red cross is on the <b>centre of the frame line corner</b> (where the two frame lines cross)</span>
<span><span class="k">n</span> no: click the centre, then <span class="k">Enter</span> saves (<span class="k">Esc</span> cancels)</span><span><span class="k">s</span> can't tell</span>
<span><span class="k">z</span> undo</span><span><span class="k">&larr;</span><span class="k">&rarr;</span> move</span></div>
<script>
let S=[],k=0,t0=0,click=null,mode='view';const $=i=>document.getElementById(i);
async function load(){S=await(await fetch('/state')).json();k=S.findIndex(o=>!o.a);if(k<0)k=0;show()}
function put(el,l,t,w,h){el.style.left=l+'px';el.style.top=t+'px';el.style.width=w+'px';el.style.height=h+'px';el.style.display='block'}
function marks(){const o=S[k];['rv','rh','gv','gh'].forEach(i=>$(i).style.display='none');if(!o)return;
 if(!click){put($('rv'),o.x*2,o.y*2-30,1,61);put($('rh'),o.x*2-30,o.y*2,61,1)}
 else{put($('gv'),click[0]*2,click[1]*2-14,1,28);put($('gh'),click[0]*2-14,click[1]*2,28,1)}}
function show(){const o=S[k];mode='view';click=null;$('msg').textContent='';
 $('pos').textContent=(k+1)+' / '+S.length;$('c').textContent=o.corner+' corner';$('done').textContent=S.filter(o=>o.a).length+' answered';
 $('prev').textContent=o.a?'saved: '+o.a:'';$('img').onload=marks;$('img').src='/img/'+o.i;t0=performance.now();marks()}
async function post(a,x,y){const o=S[k];const b={n:o.n,a:a,secs:(performance.now()-t0)/1000};if(x!=null){b.x=x;b.y=y}
 await fetch('/ans',{method:'POST',body:JSON.stringify(b)});return o}
async function put_(a,x,y){const o=await post(a,x,y);o.a=a;if(k<S.length-1)k++;show()}
$('wrap').addEventListener('click',e=>{if(mode!='click')return;const r=$('img').getBoundingClientRect();click=[(e.clientX-r.left)/2,(e.clientY-r.top)/2];marks()});
document.onkeydown=e=>{if(mode=='click'){if(e.key=='Enter'){if(!click){$('msg').textContent='click the centre first';return}put_('n',Math.round(click[0]*10)/10,Math.round(click[1]*10)/10)}
  else if(e.key=='Escape'){mode='view';click=null;$('msg').textContent='';marks()}return}
 if(e.key=='y')put_('y');else if(e.key=='s')put_('s');
 else if(e.key=='n'){mode='click';click=null;$('msg').textContent='click the centre of the corner, then Enter (Esc cancels)';marks()}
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
        items = json.loads(DRAW.read_text())["items"]
        ans = json.loads(ANSWERS.read_text()) if ANSWERS.exists() else {}
        if self.path == "/":
            return self.send(200, PAGE.encode(), "text/html; charset=utf-8")
        if self.path == "/state":  # item, crop index, corner name, crosshair, answered: nothing else
            return self.send(200, json.dumps([{"n": w["n"], "i": w["i"], "corner": w["corner"], "x": w["shown"][0], "y": w["shown"][1],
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
            ans[key] = {"answer": b["a"], "secs": round(float(b["secs"]), 1), "at": time.strftime("%Y-%m-%dT%H:%M:%S"),
                        **({"x": b["x"], "y": b["y"]} if b["a"] == "n" else {})}
        else:
            return self.send(400, b"", "text/plain")
        tmp = ANSWERS.with_suffix(".tmp"); tmp.write_text(json.dumps(ans, indent=1)); os.replace(tmp, ANSWERS)
        self.send(200, b"{}", "application/json")


def pct(v, p):
    v = sorted(v); return v[min(len(v) - 1, int(p * len(v)))] if v else None


def stats(px, m):
    return {"n": len(px), "px": {"median": statistics.median(px) if px else None, "p90": pct(px, .9), "max": max(px, default=None)},
            "m": {"median": statistics.median(m) if m else None, "p90": pct(m, .9), "max": max(m, default=None)}}


def score():
    from scipy.stats import beta
    meta = json.loads(DRAW.read_text()); ans = json.loads(ANSWERS.read_text())
    for f, h in (("finder.json", meta["finder_sha256"]), ("truth.json", meta["truth_sha256"])):
        if sha(W / f) != h:
            sys.exit(f"{f} changed since the draw")
    F = json.loads((W / "finder.json").read_text()); T = json.loads((W / "truth.json").read_text())
    pts = {}  # (sheet, corner, is_repeat) -> (answer, full-res point of the accepted or clicked spot)
    plants_acc = plants_caught = plants_cant = 0; unfound = []; reps = []
    for w in meta["items"]:
        a = ans.get(str(w["n"]))
        if not a:
            sys.exit(f"item {w['n']} not answered")
        if w.get("plant"):
            plants_acc += a["answer"] == "y"; plants_cant += a["answer"] == "s"; plants_caught += a["answer"] == "n"
            continue
        key = (w["sheet"], w["corner"])
        if a["answer"] == "s":
            if not w.get("repeat"): unfound.append(key)
            continue
        pt = tuple(F[w["sheet"]]["corners"][w["corner"]]["px"]) if a["answer"] == "y" else (w["x0"] + a["x"], w["y0"] + a["y"])
        if w.get("repeat"):
            reps.append((key, a["answer"], pt))
        else:
            pts[key] = (a["answer"], pt)
    fe_px, fe_m, te_px, te_m, rows = [], [], [], [], []
    for (s, c), (ans_, pt) in pts.items():
        mpp = T[s]["mpp"]; fp = F[s]["corners"][c]["px"]; tp = T[s]["neatline_px"][c]
        a, b = math.dist(fp, pt), math.dist(tp, pt)
        fe_px.append(a); fe_m.append(a * mpp); te_px.append(b); te_m.append(b * mpp)
        rows.append({"sheet": s, "corner": c, "answer": ans_, "mpp": mpp, "finder_vs_point_px": a, "finder_vs_point_m": a * mpp,
                     "truth_vs_point_px": b, "truth_vs_point_m": b * mpp, "finder_vs_truth_px": math.dist(fp, tp)})
    n = len({w["sheet"] for w in meta["items"]})
    wa = lambda t: sorted({r["sheet"] for r in rows if r["finder_vs_point_m"] > t})
    bound = lambda x: 1.0 if x >= n else float(beta.ppf(.95, x + 1, n - x))
    disagree, noise_px = 0, []
    for key, a2, p2 in reps:
        a1, p1 = pts.get(key, (None, None))
        if a1 is None:
            continue
        mpp = T[key[0]]["mpp"]; fp = F[key[0]]["corners"][key[1]]["px"]
        far = lambda p: math.dist(fp, p) * mpp > 50
        disagree += (a1 == "y" and a2 == "n" and far(p2)) or (a1 == "n" and a2 == "y" and far(p1))
        if a1 == a2 == "n":
            noise_px.append(math.dist(p1, p2))
    out = {"sheets": n, "corners_judged": len(pts), "yes": sum(r["answer"] == "y" for r in rows), "no": sum(r["answer"] == "n" for r in rows),
           "corners_unfound": len(unfound), "unfound": [list(u) for u in unfound],
           "plants": {"n": plants_acc + plants_caught + plants_cant, "accepted_y": plants_acc, "caught_n": plants_caught, "cant_tell_s": plants_cant},
           "finder_vs_point": stats(fe_px, fe_m), "truth_vs_point": stats(te_px, te_m),
           "wrong_accept_sheets_50m": wa(50), "wrong_accept_sheets_25m": wa(25), "wrong_accept_sheets_85m": wa(85),
           "wrong_accept_corners_50m": sum(r["finder_vs_point_m"] > 50 for r in rows),
           "bound95_over_answered_at_50m": bound(len(wa(50))),
           "truth_farther_than_finder_corners": sum(r["truth_vs_point_m"] > r["finder_vs_point_m"] for r in rows),
           "repeats": {"n": len(reps), "disagree": int(disagree), "nn_click_noise_px_median": statistics.median(noise_px) if noise_px else None},
           "rows": rows}
    if plants_acc:
        out["verdict"] = "no result: a plant was accepted (house rule); numbers are description only"
    elif len(unfound) > 10 or disagree >= 3:
        out["verdict"] = "no result"
    else:
        out["verdict"] = "pass" if len(out["wrong_accept_sheets_50m"]) <= 1 else "fail"
    SCORE.write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=1))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "page":
        port = int(sys.argv[2]) if len(sys.argv) > 2 else 8818
        print(f"http://localhost:{port}"); ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
    else:
        {"draw": draw, "crops": crops, "score": score}[cmd]()
