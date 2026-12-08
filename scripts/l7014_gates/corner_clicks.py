#!/usr/bin/env python3
"""L7014 step (a'): the corner finder against blind clicks on the frame-line centre (docs/research/l7014-gates.md, Amendment 2).
Design copied from vma-indochine scripts/indochine100k/corner_clicks_561.py. Run from the worktree root; data in git-ignored work/l7014-gates/.
  python3 scripts/l7014_gates/corner_clicks.py draw      -> work/l7014-gates/clicks-draw.json   (once)
  python3 scripts/l7014_gates/corner_clicks.py crops     -> work/l7014-gates/clicks/crops/<i>.png
  python3 scripts/l7014_gates/corner_clicks.py page [port]  -> http://localhost:8818 ; answers -> work/l7014-gates/clicks-answers.json
  python3 scripts/l7014_gates/corner_clicks.py score     -> prints; writes work/l7014-gates/clicks-score.json
Population: the 26 sheets where the finder answered, 4 corners each (104) + 10 repeats with fresh jitter. Window 480 px of the raster the PDF
driver renders (the raster the finder read), centre = the finder's corner moved by up to 140 px per axis, clamped inside the raster; shown at 2x.
The page sends only the window index, the corner name and whether it is answered. Click the centre of the printed frame line where the two lines
cross; click again to move; Enter saves; u = can't find it."""
import hashlib, json, math, os, random, statistics, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

W = Path("work/l7014-gates")
DRAW, ANSWERS, SCORE = W / "clicks-draw.json", W / "clicks-answers.json", W / "clicks-score.json"
CROPS = W / "clicks" / "crops"
SEED, S, JIT, N_REPEAT = 20261218, 480, 140, 10
K = ("NW", "NE", "SE", "SW")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def answered():
    F = json.loads((W / "finder.json").read_text()); final = json.loads((W / "final.json").read_text())["final"]
    return [s for s in final if F[s]["result"] == "ok" and F[s]["quad_ok"] and all(F[s]["corners"][k]["ok"] for k in K)], F


def draw():
    if DRAW.exists():
        sys.exit(f"{DRAW.name} exists; the draw is made once")
    sheets, F = answered()
    rng = random.Random(SEED)
    win = [{"sheet": s, "corner": c} for s in sheets for c in K]
    for w in rng.sample(win, N_REPEAT):
        win.append({**w, "repeat": True})
    for w in win:
        f = F[w["sheet"]]; x, y = f["corners"][w["corner"]]["px"]
        w["x0"] = min(max(0, round(x) - S // 2 + rng.randint(-JIT, JIT)), f["W"] - S)
        w["y0"] = min(max(0, round(y) - S // 2 + rng.randint(-JIT, JIT)), f["H"] - S)
    rng.shuffle(win)
    for i, w in enumerate(win):
        w["i"] = i
    DRAW.write_text(json.dumps({"seed": SEED, "size": S, "jitter": JIT, "sheets": sheets, "script_sha256": sha(__file__),
                                "finder_sha256": sha(W / "finder.json"), "truth_sha256": sha(W / "truth.json"), "windows": win}, indent=1))
    print(f"{len(sheets)} answered sheets; {len(win)} windows -> {DRAW}")


def crops():
    import numpy as np
    from osgeo import gdal
    from PIL import Image
    gdal.UseExceptions()
    CROPS.mkdir(parents=True, exist_ok=True)
    meta = json.loads(DRAW.read_text())
    for s in meta["sheets"]:
        ds = None
        for w in (w for w in meta["windows"] if w["sheet"] == s):
            p = CROPS / f"{w['i']}.png"
            if p.exists():
                continue
            ds = ds or gdal.Open(str(W / "pdf" / f"{s}.pdf"))
            a = ds.ReadAsArray(w["x0"], w["y0"], S, S)
            Image.fromarray(np.moveaxis(a[:3], 0, -1).astype("uint8")).save(p)
        print(s, flush=True)
    print(len(list(CROPS.glob("*.png"))), "crops")


PAGE = r"""<!doctype html><html><head><meta charset="utf-8"><title>Corners</title><style>
body{font:16px system-ui;margin:16px;background:#f4f4f0;color:#111}#bar{margin:8px 0;display:flex;gap:16px;flex-wrap:wrap}
#wrap{position:relative;display:inline-block;border:1px solid #999;cursor:crosshair}#img{display:block;width:960px;height:960px;image-rendering:pixelated}
.mk{position:absolute;background:rgba(220,0,0,.8);pointer-events:none}.k{font:13px ui-monospace,monospace;background:#ddd;padding:1px 5px;border-radius:3px}
#c{font-size:22px;font-weight:bold}</style></head><body>
<div id="bar"><b id="pos"></b><span id="c"></span><span id="done"></span><span id="prev"></span><span id="msg" style="color:#a00"></span></div>
<div id="wrap"><img id="img" draggable="false"><div class="mk" id="v" style="width:1px;height:21px;display:none"></div><div class="mk" id="h" style="height:1px;width:21px;display:none"></div></div>
<div id="bar"><span>Click the <b>centre of the printed frame line</b> where the two frame lines cross (the middle of the line, not its outer edge).</span>
<span><span class="k">Enter</span> save</span><span><span class="k">u</span> can't find it</span><span><span class="k">&larr;</span><span class="k">&rarr;</span> move</span></div>
<script>
let S=[],k=0,t0=0,pt=null;const $=id=>document.getElementById(id);
async function load(){S=await (await fetch('/state')).json();k=S.findIndex(o=>!o.status);if(k<0)k=0;show();}
function mark(){const v=$('v'),h=$('h');if(!pt){v.style.display=h.style.display='none';return;}
v.style.display=h.style.display='block';v.style.left=(pt[0]*2)+'px';v.style.top=(pt[1]*2-10)+'px';h.style.left=(pt[0]*2-10)+'px';h.style.top=(pt[1]*2)+'px';}
function show(){const o=S[k];$('img').src='/img/'+o.i;$('pos').textContent=(k+1)+' / '+S.length;$('c').textContent=o.corner+' corner';
$('done').textContent=S.filter(o=>o.status).length+' answered';$('prev').textContent=o.status?'saved':'';$('msg').textContent='';pt=null;mark();t0=performance.now();}
$('img').addEventListener('click',e=>{const r=$('img').getBoundingClientRect();pt=[(e.clientX-r.left)/2,(e.clientY-r.top)/2];mark();});
async function save(status){const o=S[k];if(status=='click'&&!pt){$('msg').textContent='click the corner first';return;}
await fetch('/answer',{method:'POST',body:JSON.stringify({i:o.i,status,x:pt?pt[0]:null,y:pt?pt[1]:null,secs:(performance.now()-t0)/1000})});
o.status=status;if(k<S.length-1)k++;show();}
document.addEventListener('keydown',e=>{if(e.key=='Enter')save('click');else if(e.key=='u')save('unfound');
else if(e.key=='ArrowRight'&&k<S.length-1){k++;show();}else if(e.key=='ArrowLeft'&&k>0){k--;show();}});
load();</script></body></html>"""


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, body, ctype):
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Cache-Control", "no-store")
        self.end_headers(); self.wfile.write(body)

    def do_GET(self):
        win = json.loads(DRAW.read_text())["windows"]
        ans = json.loads(ANSWERS.read_text()) if ANSWERS.exists() else {}
        if self.path == "/":
            return self.send(200, PAGE.encode(), "text/html; charset=utf-8")
        if self.path == "/state":  # index, corner name and whether answered: nothing else
            return self.send(200, json.dumps([{"i": w["i"], "corner": w["corner"], "status": (ans.get(str(w["i"])) or {}).get("status")}
                                              for w in win]).encode(), "application/json")
        if self.path.startswith("/img/"):
            return self.send(200, (CROPS / f"{int(self.path[5:])}.png").read_bytes(), "image/png")
        self.send(404, b"", "text/plain")

    def do_POST(self):
        b = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if b["status"] not in ("click", "unfound"):
            return self.send(400, b"", "text/plain")
        ans = json.loads(ANSWERS.read_text()) if ANSWERS.exists() else {}
        ans[str(int(b["i"]))] = {"status": b["status"], "x": b["x"], "y": b["y"], "secs": round(float(b["secs"]), 1),
                                 "at": time.strftime("%Y-%m-%dT%H:%M:%S")}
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
    first, rep, unfound = {}, {}, []
    for w in meta["windows"]:
        a = ans.get(str(w["i"]))
        if not a:
            sys.exit(f"window {w['i']} not answered")
        key = (w["sheet"], w["corner"])
        if a["status"] != "click":
            if not w.get("repeat"): unfound.append(key)
            continue
        (rep if w.get("repeat") else first)[key] = (w["x0"] + a["x"], w["y0"] + a["y"])
    fe_px, fe_m, te_px, te_m, rows = [], [], [], [], []
    for (s, c), (cx, cy) in first.items():
        mpp = T[s]["mpp"]
        fp = F[s]["corners"][c]["px"]; tp = T[s]["neatline_px"][c]
        a, b = math.dist(fp, (cx, cy)), math.dist(tp, (cx, cy))
        fe_px.append(a); fe_m.append(a * mpp); te_px.append(b); te_m.append(b * mpp)
        rows.append({"sheet": s, "corner": c, "mpp": mpp, "finder_vs_click_px": a, "finder_vs_click_m": a * mpp,
                     "truth_vs_click_px": b, "truth_vs_click_m": b * mpp, "finder_vs_truth_px": math.dist(fp, tp)})
    n = len(meta["sheets"])
    wa = lambda t, k: sorted({r["sheet"] for r in rows if r[k] > t})
    bound = lambda x: 1.0 if x >= n else float(beta.ppf(.95, x + 1, n - x))
    noise = [math.dist(rep[k], first[k]) for k in rep if k in first]
    noise_m = [d * T[k[0]]["mpp"] for d, k in ((math.dist(rep[k], first[k]), k) for k in rep if k in first)]
    out = {"sheets": n, "corners_clicked": len(first), "corners_unfound": len(unfound), "unfound": [list(u) for u in unfound],
           "finder_vs_click": stats(fe_px, fe_m), "truth_vs_click": stats(te_px, te_m),
           "wrong_accept_sheets_50m": wa(50, "finder_vs_click_m"), "wrong_accept_sheets_25m": wa(25, "finder_vs_click_m"),
           "wrong_accept_sheets_85m": wa(85, "finder_vs_click_m"),
           "wrong_accept_corners_50m": sum(r["finder_vs_click_m"] > 50 for r in rows),
           "bound95_over_answered_at_50m": bound(len(wa(50, "finder_vs_click_m"))),
           "truth_farther_than_finder_corners": sum(r["truth_vs_click_m"] > r["finder_vs_click_m"] for r in rows),
           "click_noise": {"n": len(noise), "px_median": statistics.median(noise) if noise else None, "px_max": max(noise, default=None),
                           "m_median": statistics.median(noise_m) if noise_m else None},
           "rows": rows}
    ok = len(unfound) <= 10 and (out["click_noise"]["px_median"] or 0) <= 3
    out["verdict"] = "no result" if not ok else ("pass" if len(out["wrong_accept_sheets_50m"]) <= 1 else "fail")
    SCORE.write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=1))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "page":
        port = int(sys.argv[2]) if len(sys.argv) > 2 else 8818
        print(f"http://localhost:{port}"); ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
    else:
        {"draw": draw, "crops": crops, "score": score}[cmd]()
