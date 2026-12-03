"""Series 561: measure the edge finder against blind corner clicks (pre-registered in docs/research/edge-finder-561.md).

Run from the main checkout root (the sheet JSONs live in its work/indochine-100k/):
  VMA_TILES_R2=1 work/ocr/.venv/bin/python <this> draw  -> work/indochine-100k/corner-clicks-561-draw.json (worktree, tracked)
  VMA_TILES_R2=1 work/ocr/.venv/bin/python <this> fetch -> work/indochine-100k/corner-clicks-561/crops/ (main checkout, untracked)
  python3 <this> page [port]                            -> http://localhost:8796, answers to corner-clicks-561-answers.json
  python3 <this> score                                  -> prints the table; writes corner-clicks-561-score.json

draw: placed sheets only (corners present, empty verdict), never reviewed by eye (no source_review, printed_quad_review or
boundary_verified), not one of the three misplaced/suspect sheets. 20 sheets, 4 corners each, plus 10 repeats with fresh
jitter (click noise). Each window is 480 px of the full-resolution scan, its centre moved off the detected corner by a
random jitter of up to 140 px on each axis, so the window centre does not give the answer away. The draw file holds the
window boxes only. The detected corners are read from the sheet JSONs at score time, and their sha256s are frozen here.

The page shows one window at a time at 2x, with the corner's name (NW, NE, SE, SW). It never sends the sheet, the window
origin or the detection to the browser. Click the corner of the thin inner frame line, the one the tick marks stand on
(not the thick outer border); click again to move it; Enter saves; u = can't find the corner. Answers are written at once."""
import hashlib, json, os, random, statistics, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

TRACKED = Path(__file__).resolve().parents[2] / "work/indochine-100k"
ROUND = os.environ.get("CORNER_ROUND", "1")  # 2 = the re-test on fresh sheets (edge-finder-561.md, round 2)
SUF = "" if ROUND == "1" else f"-r{ROUND}"
DRAW = TRACKED / f"corner-clicks-561{SUF}-draw.json"
ANSWERS = TRACKED / f"corner-clicks-561{SUF}-answers.json"
SCORE = TRACKED / f"corner-clicks-561{SUF}-score.json"
REFINED = TRACKED / "corner-refined-561.json"  # round 2 also scores the refined finder's corners from this file
SHEETS = Path("work/indochine-100k")
CROPS = SHEETS / f"corner-clicks-561{SUF}/crops"
SEED = 20261203 if ROUND == "1" else 20261206
N_SHEETS, N_REPEAT, S, JIT = 20, 10, 480, 140
USED = set()
if ROUND != "1":  # sheets of earlier rounds are development sheets now
    for r in range(1, int(ROUND)):
        f = TRACKED / ("corner-clicks-561-draw.json" if r == 1 else f"corner-clicks-561-r{r}-draw.json")
        USED |= set(json.loads(f.read_text())["sheet_json_sha256"])
EXCLUDE_NAMES = ("phu di", "ban khana", "kralanh")  # misplaced or suspect (tick-sheet-gate.md); both halves left out
CORNERS = ("NW", "NE", "SE", "SW")


def ipv4_only():
    """This network stalls on IPv6 for ~60 s per request (2026-12-03); requests then falls back. Force IPv4."""
    import socket
    import urllib3.util.connection as c
    c.allowed_gai_family = lambda: socket.AF_INET


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def eligible():
    out = []
    for f in sorted(SHEETS.glob("*-*-*-*-*.json")):
        d = json.loads(f.read_text())
        if not isinstance(d, dict) or "corners" not in d or d.get("verdict"):
            continue
        if d.get("source_review") or d.get("printed_quad_review") or d.get("boundary_verified"):
            continue
        if any(k in (d.get("name") or "").casefold() for k in EXCLUDE_NAMES):
            continue
        if f.stem in USED:
            continue
        out.append(f)
    return out


def draw():
    if DRAW.exists():
        sys.exit(f"{DRAW.name} exists; the draw is made once")
    rng = random.Random(SEED)
    pool = eligible()
    sheets = sorted(rng.sample(pool, N_SHEETS))
    win = []
    for f in sheets:
        d = json.loads(f.read_text())
        for c in CORNERS:
            win.append({"sheet": f.stem, "corner": c})
    for w in rng.sample(win, N_REPEAT):
        win.append({**w, "repeat": True})
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "work/ocr/scripts"))  # this worktree's iiif (info.json via R2)
    if not os.environ.get("VMA_TILES_R2"):
        sys.exit("set VMA_TILES_R2=1: read tiles from tiles.maparchive.vn only")
    ipv4_only()
    import iiif_tiles as T
    size = {f.stem: T.get_image_info("https://iiif.maparchive.vn/iiif/" + f.stem) for f in sheets}
    for w in win:  # the window is kept inside the scan (clamped), so the corner may sit off-centre by more than JIT
        d = json.loads((SHEETS / f"{w['sheet']}.json").read_text())
        x, y = d["corners"][w["corner"]]
        W, Hh = size[w["sheet"]]["width"], size[w["sheet"]]["height"]
        w["x0"] = min(max(0, round(x) - S // 2 + rng.randint(-JIT, JIT)), W - S)
        w["y0"] = min(max(0, round(y) - S // 2 + rng.randint(-JIT, JIT)), Hh - S)
    rng.shuffle(win)
    for i, w in enumerate(win):
        w["i"] = i
    meta = {"seed": SEED, "pool": len(pool), "size": S, "jitter": JIT,
            "sheet_json_sha256": {f.stem: sha(f) for f in sheets}, "windows": win}
    DRAW.write_text(json.dumps(meta, indent=1))
    print(f"pool {len(pool)} sheets; drew {N_SHEETS}; {len(win)} windows -> {DRAW}")


def fetch():
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "work/ocr/scripts"))  # this worktree's iiif (info.json via R2)
    if not os.environ.get("VMA_TILES_R2"):
        sys.exit("set VMA_TILES_R2=1: read tiles from tiles.maparchive.vn only")
    ipv4_only()
    import iiif_tiles as T
    CROPS.mkdir(parents=True, exist_ok=True)
    bad = []
    for w in json.loads(DRAW.read_text())["windows"]:
        p = CROPS / f"{w['i']}.png"
        if p.exists():
            continue
        st = {}
        im = T.fetch_crop_level0("https://iiif.maparchive.vn/iiif/" + w["sheet"], w["x0"], w["y0"], S, S, S,
                                 stats=st, max_workers=6)
        if st.get("coverage", 0) < 1:
            bad.append(w["i"]); continue
        im.convert("RGB").save(p)
    print(len(list(CROPS.glob("*.png"))), "saved;", len(bad), "failed", bad)


PAGE = r"""<!doctype html><html><head><meta charset="utf-8"><title>Corners</title><style>
body{font:16px system-ui;margin:16px;background:#f4f4f0;color:#111}#bar{margin:8px 0;display:flex;gap:16px;flex-wrap:wrap}
#wrap{position:relative;display:inline-block;border:1px solid #999;cursor:crosshair}#img{display:block;width:960px;height:960px;image-rendering:pixelated}
.mk{position:absolute;background:rgba(220,0,0,.8);pointer-events:none}.k{font:13px ui-monospace,monospace;background:#ddd;padding:1px 5px;border-radius:3px}
#c{font-size:22px;font-weight:bold}</style></head><body>
<div id="bar"><b id="pos"></b><span id="c"></span><span id="done"></span><span id="prev"></span><span id="msg" style="color:#a00"></span></div>
<div id="wrap"><img id="img" draggable="false"><div class="mk" id="v" style="width:1px;height:21px;display:none"></div><div class="mk" id="h" style="height:1px;width:21px;display:none"></div></div>
<div id="bar"><span>Click the corner of the <b>thin inner frame line</b> (the line the tick marks stand on), not the thick outer border.</span>
<span><span class="k">Enter</span> save</span><span><span class="k">u</span> can't find it</span><span><span class="k">←</span><span class="k">→</span> move</span></div>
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


def q(v, p):
    v = sorted(v); return v[min(len(v) - 1, int(p * len(v)))]


def score():
    meta = json.loads(DRAW.read_text()); ans = json.loads(ANSWERS.read_text())
    for sid, h in meta["sheet_json_sha256"].items():
        if sha(SHEETS / f"{sid}.json") != h:
            sys.exit(f"sheet JSON changed since the draw: {sid}")
    sources = {"stored": None}
    if ROUND != "1":
        sources["refined"] = json.loads(REFINED.read_text())
    out = {}
    for name, src in sources.items():
        out[name] = score_one(meta, ans, src)
    out = out["stored"] if ROUND == "1" else out
    SCORE.write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))


def score_one(meta, ans, src):
    first, rep, unfound = {}, {}, 0
    for w in meta["windows"]:
        a = ans.get(str(w["i"]))
        if not a:
            sys.exit(f"window {w['i']} not answered")
        if a["status"] != "click":
            unfound += 1; continue
        d = json.loads((SHEETS / f"{w['sheet']}.json").read_text())
        dx, dy = (src[w["sheet"]][w["corner"]] if src is not None else d["corners"][w["corner"]])
        cx, cy = w["x0"] + a["x"], w["y0"] + a["y"]
        key = (w["sheet"], w["corner"])
        (rep if w.get("repeat") else first)[key] = (cx, cy, dx, dy, d["m_per_px"])
    err_px, err_m, per_sheet = [], [], {}
    for (sid, c), (cx, cy, dx, dy, (mx, my)) in first.items():
        e = ((cx - dx) ** 2 + (cy - dy) ** 2) ** .5
        m = (((cx - dx) * mx) ** 2 + ((cy - dy) * my) ** 2) ** .5
        err_px.append(e); err_m.append(m); per_sheet[sid] = max(per_sheet.get(sid, 0), m)
    noise = [((rep[k][0] - first[k][0]) ** 2 + (rep[k][1] - first[k][1]) ** 2) ** .5 for k in rep if k in first]
    out = {"corners": len(err_px), "unfound": unfound,
           "px": {"median": statistics.median(err_px), "p90": q(err_px, .9), "max": max(err_px)},
           "m": {"median": statistics.median(err_m), "p90": q(err_m, .9), "max": max(err_m)},
           "click_noise_px": {"n": len(noise), "median": statistics.median(noise) if noise else None,
                              "max": max(noise) if noise else None},
           "sheets_over_100m": sorted(s for s, m in per_sheet.items() if m > 100)}
    return out


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "page":
        port = int(sys.argv[2]) if len(sys.argv) > 2 else 8796
        print(f"http://localhost:{port}"); ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
    else:
        {"draw": draw, "fetch": fetch, "score": score}[cmd]()
