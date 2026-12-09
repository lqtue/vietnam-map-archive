#!/usr/bin/env python3
"""L7014 fresh-sheet test, yes/no page (rule: docs/research/l7014-edge-fresh.md). Copied from corner_yn.py. Run from the worktree root; data in git-ignored work/l7014-gates/edge-fresh/.
  python3 -I scripts/l7014_gates/edge_yn.py draw         -> items.json + plants.json (once; needs finder-edge.json, finder-centre.json, final.json from edge_fresh.py run)
  python3 -I scripts/l7014_gates/edge_yn.py crops        -> crops/<i>.png (300 ppi raster windows, 480 px)
  python3 -I scripts/l7014_gates/edge_yn.py page [port]  -> http://localhost:8819 ; answers -> answers.json
  python3 -I scripts/l7014_gates/edge_yn.py score        -> prints; writes score.json
Keys: y = the red cross is on the centre of the frame-line corner (where the centres of the two frame lines cross); n = no, click the centre, Enter saves; s = can't tell; z = undo; left/right move.
The browser gets the item number, corner name, cross position and whether answered. Never the sheet, either finder, the source of the shown corner or the plant list."""
import hashlib, json, math, os, random, statistics, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

W = Path("work/l7014-gates"); E = W / "edge-fresh"
ITEMS, PLANTS, ANSWERS, SCORE = E / "items.json", E / "plants.json", E / "answers.json", E / "score.json"
CROPS = E / "crops"
SEED_WIN, SEED_PLANT, FRAC, S, JIT = 20261223, 20261224, 0.10, 480, 140
MPP = 0.0254 / 300 * 50000          # m per px at 300 ppi, 1:50,000
PLANT_LO_PX, PLANT_HI_PX = 60 / MPP, 30.0     # 60 m to 127 m
K = ("NW", "NE", "SE", "SW")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def corners_of(edge, cen, s):
    """{corner: {"edge": [x,y] or None, "centre": [x,y] or None}} in the 300 ppi raster, answered corners only."""
    out = {}
    for k in K:
        e = (edge[s].get("corners") or {}).get(k)
        c = cen[s]["corners"][k] if cen[s].get("result") == "ok" else None
        ce = None
        if c and c["ok"] and all(c["centred"].values()):
            f = edge[s]["W"] / cen[s]["W"], edge[s]["H"] / cen[s]["H"]
            ce = [c["px"][0] * f[0], c["px"][1] * f[1]]
        out[k] = {"edge": list(e["px"]) if e and e["ok"] else None, "centre": ce}
    return out


def draw():
    if ITEMS.exists():
        sys.exit("items.json exists; the draw is made once")
    if ANSWERS.exists():
        sys.exit("answers exist")
    edge = json.loads((E / "finder-edge.json").read_text()); cen = json.loads((E / "finder-centre.json").read_text())
    final = json.loads((E / "final.json").read_text())["final"]
    rng = random.Random(SEED_WIN)
    items = []
    for s in final:
        sz = (edge[s].get("W"), edge[s].get("H"))
        if not sz[0]:
            from osgeo import gdal
            gdal.UseExceptions()
            ds = gdal.OpenEx(str(E / "pdf" / f"{s}.pdf"), open_options=["DPI=300"]); sz = (ds.RasterXSize, ds.RasterYSize)
        for k, c in corners_of(edge, cen, s).items():
            src = "edge" if c["edge"] else ("centre" if c["centre"] else None)
            if not src:
                continue
            x, y = c[src]
            items.append({"sheet": s, "corner": k, "src": src, "edge": c["edge"], "centre": c["centre"], "W": sz[0], "H": sz[1],
                          "x0": min(max(0, round(x) - S // 2 + rng.randint(-JIT, JIT)), sz[0] - S),
                          "y0": min(max(0, round(y) - S // 2 + rng.randint(-JIT, JIT)), sz[1] - S), "shown_full": [x, y]})
    for w in items:
        w["shown"] = [w["shown_full"][0] - w["x0"], w["shown_full"][1] - w["y0"]]
    pr = random.Random(SEED_PLANT)
    n_plant = round(FRAC * len(items))
    plants = []
    for idx in sorted(pr.sample(range(len(items)), n_plant)):   # distinct corners; a plant is an extra window on a real corner
        r = items[idx]; x, y = r["shown_full"]
        w = {**r, "plant": True}
        w["x0"] = min(max(0, round(x) - S // 2 + pr.randint(-JIT, JIT)), r["W"] - S)
        w["y0"] = min(max(0, round(y) - S // 2 + pr.randint(-JIT, JIT)), r["H"] - S)
        d = pr.uniform(PLANT_LO_PX, PLANT_HI_PX); a = pr.uniform(0, 2 * math.pi)
        sx, sy = x + d * math.cos(a) - w["x0"], y + d * math.sin(a) - w["y0"]
        assert 0 < sx < S and 0 < sy < S and d * MPP > 50, (w["sheet"], w["corner"], sx, sy)
        w["off_px"], w["off_m"] = d, d * MPP; w["shown"] = [sx, sy]
        plants.append(w)
    items = items + plants
    rng.shuffle(items)
    for n, w in enumerate(items):
        w["n"] = n; w["i"] = n
        w["shown"] = [round(v, 1) for v in w["shown"]]
    ITEMS.write_text(json.dumps({"seed": SEED_WIN, "seed_plant": SEED_PLANT, "size": S, "script_sha256": sha(__file__),
                                 "finder_edge_sha256": sha(E / "finder-edge.json"), "finder_centre_sha256": sha(E / "finder-centre.json"),
                                 "draw_sha256": sha(E / "draw.json"), "sheets": final, "items": items}, indent=1))
    PLANTS.write_text(json.dumps({"seed": SEED_PLANT, "planted": [{"n": w["n"], "sheet": w["sheet"], "corner": w["corner"], "off_px": w["off_px"], "off_m": w["off_m"]} for w in items if w.get("plant")]}, indent=1))
    print(len(items), "items;", len(plants), "plants; offsets m:", sorted(round(p["off_m"]) for p in plants),
          "; real items", len(items) - len(plants), "edge-shown", sum(1 for w in items if not w.get("plant") and w["src"] == "edge"),
          "centre-shown", sum(1 for w in items if not w.get("plant") and w["src"] == "centre"))


def crops():
    import numpy as np
    from osgeo import gdal
    from PIL import Image
    gdal.UseExceptions()
    CROPS.mkdir(parents=True, exist_ok=True)
    cache = {}
    for w in json.loads(ITEMS.read_text())["items"]:
        p = CROPS / f"{w['i']}.png"
        if p.exists():
            continue
        ds = cache.get(w["sheet"]) or gdal.OpenEx(str(E / "pdf" / f"{w['sheet']}.pdf"), open_options=["DPI=300"])
        cache = {w["sheet"]: ds}
        a = ds.ReadAsArray(w["x0"], w["y0"], S, S)
        Image.fromarray(np.moveaxis(a[:3], 0, -1).astype("uint8")).save(p)
    print(len(list(CROPS.glob("*.png"))), "crops")


PAGE = r"""<!doctype html><html><head><meta charset="utf-8"><title>Corners yes/no (fresh)</title><style>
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
        items = json.loads(ITEMS.read_text())["items"]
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
    meta = json.loads(ITEMS.read_text()); ans = json.loads(ANSWERS.read_text())
    for f, h in (("finder-edge.json", meta["finder_edge_sha256"]), ("finder-centre.json", meta["finder_centre_sha256"]), ("draw.json", meta["draw_sha256"])):
        if sha(E / f) != h:
            sys.exit(f"{f} changed since the items were drawn")
    plants_acc = plants_caught = plants_cant = 0
    acc = {}   # (sheet, corner) -> (answer, accepted point in full-res px, secs)
    cant = set()
    items_by = {}
    secs = []
    for w in meta["items"]:
        a = ans.get(str(w["n"]))
        if not a:
            sys.exit(f"item {w['n']} not answered")
        secs.append(a["secs"])
        if w.get("plant"):
            plants_acc += a["answer"] == "y"; plants_cant += a["answer"] == "s"; plants_caught += a["answer"] == "n"
            continue
        key = (w["sheet"], w["corner"]); items_by[key] = w
        if a["answer"] == "s":
            cant.add(key); continue
        acc[key] = (a["answer"], tuple(w["shown_full"]) if a["answer"] == "y" else (w["x0"] + a["x"], w["y0"] + a["y"]))
    sheets = meta["sheets"]; n = len(sheets)
    bound = lambda x: 1.0 if x >= n else float(beta.ppf(.95, x + 1, n - x))
    res = {}
    for F in ("edge", "centre"):
        corner_answered = sum(1 for w in items_by.values() if w[F])
        rows, answered, unjudged = [], [], []
        for s in sheets:
            ks = [(s, k) for k in K]
            if not all((k in items_by and items_by[k][F]) for k in ks):
                continue                      # F does not answer all four corners
            if any(k in cant for k in ks):
                unjudged.append(s); continue
            answered.append(s)
            for k in ks:
                a_, pt = acc[k]; fp = items_by[k][F]
                d = math.dist(fp, pt)
                rows.append({"sheet": s, "corner": k[1], "answer": a_, "shown": items_by[k]["src"], "px": d, "m": d * MPP})
        wa = lambda t: sorted({r["sheet"] for r in rows if r["m"] > t})
        m_ = [r["m"] for r in rows]; px = [r["px"] for r in rows]
        pct = lambda v, p: sorted(v)[min(len(v) - 1, int(p * len(v)))] if v else None
        res[F] = {"corners_answered_of_200": corner_answered, "sheets_answered": len(answered), "sheets_unjudged_because_s": unjudged,
                  "wrong_accept_sheets_50m": wa(50), "wrong_accept_sheets_25m": wa(25), "wrong_accept_sheets_85m": wa(85),
                  "bound95_over_50_sheets_at_50m": bound(len(wa(50))),
                  "corner_error_m": {"n": len(m_), "median": statistics.median(m_) if m_ else None, "p90": pct(m_, .9), "max": max(m_, default=None)},
                  "corner_error_px": {"median": statistics.median(px) if px else None, "p90": pct(px, .9), "max": max(px, default=None)},
                  "yes_among_judged_corners": sum(r["answer"] == "y" for r in rows), "no_among_judged_corners": sum(r["answer"] == "n" for r in rows),
                  "pass": len(answered) >= 25 and len(wa(50)) <= 1, "rows": rows}
    e, c = res["edge"], res["centre"]
    out = {"sheets": n, "items_real": len(items_by), "items_edge_shown": sum(w["src"] == "edge" for w in items_by.values()),
           "items_centre_shown": sum(w["src"] == "centre" for w in items_by.values()), "cant_tell": sorted(f"{a}:{b}" for a, b in cant),
           "plants": {"n": plants_acc + plants_caught + plants_cant, "accepted_y": plants_acc, "caught_n": plants_caught, "cant_tell_s": plants_cant},
           "secs_median": statistics.median(secs), "secs_total_min": sum(secs) / 60, "edge": e, "centre": c,
           "kill_whole_edge_line": e["sheets_answered"] <= c["sheets_answered"] and len(e["wrong_accept_sheets_50m"]) >= len(c["wrong_accept_sheets_50m"])}
    out["verdict"] = "no result: a plant was accepted (house rule); numbers are description only" if plants_acc else "scored"
    SCORE.write_text(json.dumps(out, indent=1))
    print(json.dumps({k: ({kk: vv for kk, vv in v.items() if kk != "rows"} if isinstance(v, dict) and "rows" in v else v) for k, v in out.items()}, indent=1))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "page":
        port = int(sys.argv[2]) if len(sys.argv) > 2 else 8819
        print(f"http://localhost:{port}"); ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
    else:
        {"draw": draw, "crops": crops, "score": score}[cmd]()
