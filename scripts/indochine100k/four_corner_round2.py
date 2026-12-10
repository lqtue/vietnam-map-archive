#!/usr/bin/env python3
"""Four-corner rebuild, round 2: one short blind corner page for Tuệ (both editions), then C2r and Br.
Rule: docs/research/four-corner-rebuild.md, section "Round 2" (committed before any corner was drawn). Local only: nothing is written to Allmaps, Supabase, R2 or the site.
Run from the repo root. Data in git-ignored work/indochine-100k/four-corner-round2/ (or $R2_DIR).
  VMA_TILES_R2=1 python3 scripts/indochine100k/four_corner_round2.py draw   -> items.json (private), crops/<n>.png, plants.json; at most 60 fresh crops, from the tiles host only
  python3 scripts/indochine100k/four_corner_round2.py page [port]            -> http://localhost:8826 ; answers -> answers.json
  python3 scripts/indochine100k/four_corner_round2.py score                  -> checks the sitting (refuses if unfinished or a plant was accepted); writes round2-corners.json
  python3 scripts/indochine100k/four_corner_round2.py rebuild                -> score check, then candidates C2r (rebuild/c2) and Br (rebuild/b), the marks (a)-(e) with four_corner_rebuild.score, rebuild/marks.json
Keys: y = the red cross is on the crossing of the centres of the map's own edge lines; n = no, click the right spot, Enter saves (Esc cancels); s = can't tell; z = undo; left/right = move.
The browser gets the item number, the corner name, the picture, the window size, the cross position and the saved answer. Never the sheet, the edition, where the cross came from, why the item is there or the plant list."""
import hashlib, json, math, os, random, shutil, statistics, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parents[2] / "scripts/lib"))
import four_corner_rebuild as F

ROOT = HERE.parents[2]
W = ROOT / "work/indochine-100k"
R1 = F.OUT                                                    # round 1 results (frozen)
D = Path(os.environ.get("R2_DIR", W / "four-corner-round2"))
ITEMS, PLANTS, ANSWERS, CROPS, SRC, CORNERS_OUT = D / "items.json", D / "plants.json", D / "answers.json", D / "crops", D / "src", D / "round2-corners.json"
RB = D / "rebuild"
MAIN = Path(os.environ.get("MAIN_CHECKOUT_WORK", Path.home() / "Work/Projects/vietnam-map-archive/work/indochine-100k"))   # cached 2nd-edition strips live here
SRC_DIRS = {1: W / "corner-audit-325/crops", 2: MAIN / "corner-refine-561"}                   # 600 px windows around the live corner, each with a .json origin
CORN = F.CORN
SEED_WIN, SEED_PLANT, SEED_ORDER = 20261210, 20261211, 20261212
WIN, JIT, S_FETCH = 200, 40, 600           # shown window (source px), off-centre shift, fresh crop size
WIDE_IF, WIDE_PAD, WIDE_JIT, SHOW = 60.0, 300, 60, 800   # a cross > 60 px from the live corner gets a wide window: both corners + 300 px each side, shown at 800 px
PLANT_LO, PLANT_HI, PLANT_FRAC, PLANT_MIN = 6.0, 15.0, 0.10, 5
CROP_LIMIT = 60
NOISE_PX = 3.0                              # 1st edition: a click within 3 px of live is not applied (as candidate A)
PORT = int(os.environ.get("CORNER_ROUND2_PORT", 8826))


def key(sid, c):
    return f"{sid}|{c}"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


# ---------------------------------------------------------------- the item list
def corners_of(pair):
    """the corners at both ends of a failing corner pair (4 entries) or side point (7 entries: the two ends of the side on both sheets)."""
    if len(pair) == 4:
        return [(pair[0], pair[1]), (pair[2], pair[3])]
    return [(pair[0], pair[1]), (pair[0], pair[2]), (pair[3], pair[4]), (pair[3], pair[5])]


def spec():
    """-> list of dicts: ed, sid, c, groups, cand (the cross, full-res px), live (mask corner)."""
    live2, n2 = F.load_live2()
    live1, n1 = F.load_live1()
    found = F.found2()
    sc = json.loads((R1 / "score.json").read_text())
    CF = F.cf()
    got = {}

    def add(ed, sid, c, grp, cand=None):
        ann = (live2 if ed == 2 else live1)[sid]
        live = CF.mask_of(ann)[CORN.index(c)]
        r = got.setdefault((sid, c), dict(ed=ed, sid=sid, c=c, groups=[], live=list(live), cand=None))
        if grp not in r["groups"]:
            r["groups"].append(grp)
        if cand is not None:
            r["cand"] = list(cand)

    # group 1: both ends of every join that failed (c)
    for e in sc["c2"]["joins"]["_worse20"]:
        for sid, c in corners_of(e["pair"]):
            add(2, sid, c, 1)
    for k in ("joins_T1_tue_else_side_finder", "joins_T2_tue_else_v2"):
        for e in sc["first_b"][k]["_worse20"]:
            for sid, c in corners_of(e["pair"]):
                add(1, sid, c, 1)
    # group 2: the four v2 moves over 6 px (the cross is the v2 corner; B left them live)
    for r in json.loads((R1 / "v2-over-6px-listed.json").read_text()):
        add(1, r["sid"], r["c"], 2, cand=r["v2"])
    # group 3: the held / left-out sheets of C2
    by_name = {v: k for k, v in n2.items()}
    for c in CORN:
        add(2, by_name["Bi-Nhi (W)"], c, 3)
    for nm in ("Vang Vieng (W)", "Quan-Ba (E)"):
        for c in ("NW", "SW"):
            add(2, by_name[nm], c, 3)
    for (sid, c), r in got.items():
        if r["cand"] is None:
            if r["ed"] == 2:
                r["cand"] = list(found[sid][c])
            else:   # B's corner: the candidate's mask corner where B rebuilt the sheet, else live
                for d in ("ready", "held"):
                    f = R1 / "b" / d / f"{sid}.json"
                    if f.exists():
                        r["cand"] = list(CF.mask_of(json.loads(f.read_text()))[CORN.index(c)])
                        break
                else:
                    r["cand"] = list(r["live"])
        r["name"] = (n2 if r["ed"] == 2 else n1)[sid]
        r["cand"] = [round(v, 2) for v in r["cand"]]
        r["live"] = [round(v, 2) for v in r["live"]]
    return sorted(got.values(), key=lambda r: (r["ed"], r["sid"], r["c"])), live1, live2


# ---------------------------------------------------------------- windows and crops
def _clamp(v, lo, hi):
    return min(max(v, lo), hi)


def window_in(rng, cross, org, S):
    """a WIN window inside a source crop of side S whose origin is org; the cross sits 25-175 px in, off-centre by a random shift. -> ox, oy (full-res), sx, sy (in window), ok"""
    cx, cy = cross[0] - org[0], cross[1] - org[1]
    ox = _clamp(round(cx) - WIN // 2 + rng.randint(-JIT, JIT), max(0, round(cx) - WIN + 25), min(S - WIN, round(cx) - 25))
    oy = _clamp(round(cy) - WIN // 2 + rng.randint(-JIT, JIT), max(0, round(cy) - WIN + 25), min(S - WIN, round(cy) - 25))
    sx, sy = cx - ox, cy - oy
    return org[0] + ox, org[1] + oy, sx, sy, (0 <= ox <= S - WIN and 0 <= oy <= S - WIN and 25 <= sx <= WIN - 25 and 25 <= sy <= WIN - 25)


def cached_source(r):
    """(png path, origin) of a cached 600 px crop in which a window can hold the cross 25-175 px in, else None."""
    for d in (SRC_DIRS[r["ed"]], SRC):
        f = d / f"{r['sid']}_{r['c']}.png"
        j = f.with_suffix(".json")
        if f.exists() and j.exists():
            org = json.loads(j.read_text())
            cx, cy = r["cand"][0] - org[0], r["cand"][1] - org[1]
            if 25 <= cx <= S_FETCH - 25 and 25 <= cy <= S_FETCH - 25 and (cx - 175 <= S_FETCH - WIN) and (cy - 175 <= S_FETCH - WIN):
                return f, org
    return None


def wide_box(r, size):
    """source window (x0, y0, side) that holds the cross and the live corner with WIDE_PAD each side, centred on their midpoint and moved by a random amount."""
    (ax, ay), (bx, by) = r["cand"], r["live"]
    side = int(round(math.dist((ax, ay), (bx, by)) + 2 * WIDE_PAD))
    rng = random.Random(f"{SEED_WIN}{r['sid']}{r['c']}")
    mx, my = (ax + bx) / 2 + rng.randint(-WIDE_JIT, WIDE_JIT), (ay + by) / 2 + rng.randint(-WIDE_JIT, WIDE_JIT)
    w, h = size
    return _clamp(round(mx - side / 2), 0, max(0, w - side)), _clamp(round(my - side / 2), 0, max(0, h - side)), min(side, w, h)


def draw():
    from PIL import Image
    if ITEMS.exists() or ANSWERS.exists():
        sys.exit("items or answers exist; the draw is made once")
    rows, live1, live2 = spec()
    CF = F.cf()
    for r in rows:
        r["wide"] = math.dist(r["cand"], r["live"]) > WIDE_IF
    need = [r for r in rows if r["wide"] or cached_source(r) is None]
    print(len(rows), "corners;", sum(r["wide"] for r in rows), "wide;", len(need), "crops to fetch", flush=True)
    if len(need) > CROP_LIMIT:
        sys.exit(f"{len(need)} fresh crops needed, limit {CROP_LIMIT}: stop")
    if need and not os.environ.get("VMA_TILES_R2"):
        sys.exit("set VMA_TILES_R2=1: pictures come from the tiles host only, never the Worker")
    CROPS.mkdir(parents=True, exist_ok=True); SRC.mkdir(parents=True, exist_ok=True)
    fetched = 0
    if need:
        sys.path.insert(0, str(ROOT / "work/core"))
        import socket
        import urllib3.util.connection as uc
        uc.allowed_gai_family = lambda: socket.AF_INET
        from vma_core import iiif as T
    wides = {}
    for r in need:
        ann = (live2 if r["ed"] == 2 else live1)[r["sid"]]
        base, w, h = CF.size_of(ann)
        st = {}
        if r["wide"]:
            x0, y0, side = wide_box(r, (w, h))
            im = T.fetch_crop_level0(base, x0, y0, side, side, SHOW, stats=st, max_workers=6)
            fetched += 1
            if st.get("coverage", 0) < 1:
                sys.exit(f"incomplete crop {r['sid']} {r['c']}")
            wides[(r["sid"], r["c"])] = (im.convert("RGB"), x0, y0, side)
        else:
            x0 = _clamp(round(r["cand"][0]) - S_FETCH // 2, 0, w - S_FETCH); y0 = _clamp(round(r["cand"][1]) - S_FETCH // 2, 0, h - S_FETCH)
            im = T.fetch_crop_level0(base, x0, y0, S_FETCH, S_FETCH, S_FETCH, stats=st, max_workers=6)
            fetched += 1
            if st.get("coverage", 0) < 1:
                sys.exit(f"incomplete crop {r['sid']} {r['c']}")
            im.convert("RGB").save(SRC / f"{r['sid']}_{r['c']}.png"); (SRC / f"{r['sid']}_{r['c']}.json").write_text(json.dumps([x0, y0]))
        print("fetched", fetched, "of", len(need), flush=True)
    rng = random.Random(SEED_WIN)
    items = []
    for r in rows:
        w = dict(r, plant=False)
        if r["wide"]:
            im, x0, y0, side = wides[(r["sid"], r["c"])]
            w.update(x0=x0, y0=y0, win=side, shown=[r["cand"][0] - x0, r["cand"][1] - y0], img=im)
        else:
            f, org = cached_source(r)
            for _ in range(50):
                ox, oy, sx, sy, ok = window_in(rng, r["cand"], org, Image.open(f).size[0])
                if ok:
                    break
            assert ok, (r["sid"], r["c"])
            w.update(x0=ox, y0=oy, win=WIN, shown=[sx, sy], src=str(f), org=org)
        items.append(w)
    # plants: a cross 6-15 px off the corner, on ordinary windows only
    pr = random.Random(SEED_PLANT)
    plain = [w for w in items if not w["wide"]]
    npl = max(PLANT_MIN, math.ceil(PLANT_FRAC * len(items)))
    plants = []
    for w in pr.sample(plain, npl):
        f, org = Path(w["src"]), w["org"]
        for _ in range(100):
            d, a = pr.uniform(PLANT_LO, PLANT_HI), pr.uniform(0, 2 * math.pi)
            cross = (w["cand"][0] + d * math.cos(a), w["cand"][1] + d * math.sin(a))
            ox, oy, sx, sy, ok = window_in(pr, cross, org, Image.open(f).size[0])
            if ok and 20 < sx < WIN - 20 and 20 < sy < WIN - 20:
                break
        assert ok
        plants.append(dict(w, plant=True, x0=ox, y0=oy, shown=[sx, sy], off_px=round(d, 2)))
    allw = items + plants
    random.Random(SEED_ORDER).shuffle(allw)
    for n, w in enumerate(allw):
        w["n"] = n
        w["shown"] = [round(v, 1) for v in w["shown"]]
        if w["wide"]:
            im = w.pop("img", None) or wides[(w["sid"], w["c"])][0]
            im.save(CROPS / f"{n}.png")
        else:
            im = Image.open(w["src"]).convert("RGB")
            im.crop((w["x0"] - w["org"][0], w["y0"] - w["org"][1], w["x0"] - w["org"][0] + WIN, w["y0"] - w["org"][1] + WIN)).save(CROPS / f"{n}.png")
        w.pop("img", None)
    ITEMS.write_text(json.dumps(dict(seed=[SEED_WIN, SEED_PLANT, SEED_ORDER], crops_fetched=fetched, round1_score_sha256=sha(R1 / "score.json"), items=allw), indent=1))
    PLANTS.write_text(json.dumps(dict(planted=[dict(n=w["n"], off_px=w["off_px"]) for w in allw if w["plant"]]), indent=1))
    print(len(allw), "items =", len(items), "real +", len(plants), "plants;", sum(w["wide"] for w in allw), "wide;", fetched, "crops fetched")


# ---------------------------------------------------------------- the page
PAGE = r"""<!doctype html><html><head><meta charset="utf-8"><title>Frame corners</title><style>
body{font:16px system-ui;margin:16px;background:#f4f4f0;color:#111}#bar{margin:8px 0;display:flex;gap:16px;flex-wrap:wrap;align-items:baseline}
#wrap{position:relative;display:inline-block;border:1px solid #999;line-height:0}#img{display:block;width:800px;height:800px;image-rendering:pixelated}
.mk{position:absolute;pointer-events:none}.red{background:rgba(220,0,0,.85)}.grn{background:rgba(0,150,0,.95)}
.k{font:13px ui-monospace,monospace;background:#ddd;padding:1px 5px;border-radius:3px}#c{font-size:22px;font-weight:bold}</style></head><body>
<div id="bar"><b id="pos"></b><span id="c"></span><span id="done"></span><span id="prev"></span><span id="msg" style="color:#a00;font-weight:bold"></span></div>
<div id="wrap"><img id="img" draggable="false"><div class="mk red" id="rv"></div><div class="mk red" id="rh"></div><div class="mk grn" id="gv"></div><div class="mk grn" id="gh"></div></div>
<div id="bar"><span><span class="k">y</span> the red cross is on the <b>crossing of the centres of the map's own edge lines</b> (the printed corner of the map frame)</span>
<span><span class="k">n</span> no: click the right spot, then <span class="k">Enter</span> saves (<span class="k">Esc</span> cancels)</span><span><span class="k">s</span> can't tell</span>
<span><span class="k">z</span> undo</span><span><span class="k">&larr;</span><span class="k">&rarr;</span> move</span></div>
<script>
let S=[],k=0,t0=0,click=null,mode='view';const $=i=>document.getElementById(i);
async function load(){S=await(await fetch('/state')).json();k=S.findIndex(o=>!o.a);if(k<0)k=0;show()}
const Zf=()=>800/S[k].win;
function put(el,l,t,w,h){el.style.left=l+'px';el.style.top=t+'px';el.style.width=w+'px';el.style.height=h+'px';el.style.display='block'}
function marks(){const o=S[k];['rv','rh','gv','gh'].forEach(i=>$(i).style.display='none');if(!o)return;const Z=Zf();
 if(!click){put($('rv'),o.x*Z,o.y*Z-250,1,501);put($('rh'),o.x*Z-250,o.y*Z,501,1)}
 else{put($('gv'),click[0]*Z,click[1]*Z-150,1,301);put($('gh'),click[0]*Z-150,click[1]*Z,301,1)}}
function show(){const o=S[k];mode='view';click=null;$('msg').textContent='';
 $('pos').textContent=(k+1)+' / '+S.length;$('c').textContent=o.corner+' corner';$('done').textContent=S.filter(o=>o.a).length+' answered';
 $('prev').textContent=o.a?'saved: '+o.a:'';$('img').onload=marks;$('img').src='/img/'+o.i;t0=performance.now();marks()}
async function post(a,x,y){const o=S[k];const b={n:o.n,a:a,ms:Math.round(performance.now()-t0)};if(x!=null){b.x=x;b.y=y}
 await fetch('/ans',{method:'POST',body:JSON.stringify(b)});return o}
async function put_(a,x,y){const o=await post(a,x,y);o.a=a;if(k<S.length-1)k++;show()}
$('wrap').addEventListener('click',e=>{if(mode!='click')return;const r=$('img').getBoundingClientRect(),Z=Zf();click=[(e.clientX-r.left)/Z,(e.clientY-r.top)/Z];marks()});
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
        if self.path == "/state":     # item, picture index, corner name, window size, cross, answered: nothing else
            return self.send(200, json.dumps([{"n": w["n"], "i": w["n"], "corner": w["c"], "win": w["win"] if w["wide"] else WIN, "x": w["shown"][0], "y": w["shown"][1],
                                               "a": (ans.get(str(w["n"])) or {}).get("answer")} for w in items]).encode(), "application/json")
        if self.path.startswith("/img/") and self.path[5:].isdigit():
            f = CROPS / f"{int(self.path[5:])}.png"
            if f.exists():
                return self.send(200, f.read_bytes(), "image/png")
        self.send(404, b"", "text/plain")

    def do_POST(self):
        b = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        ans = json.loads(ANSWERS.read_text()) if ANSWERS.exists() else {}
        k = str(int(b["n"]))
        if b["a"] is None:
            ans.pop(k, None)
        elif b["a"] in ("y", "n", "s"):
            if b["a"] == "n" and b.get("x") is None:
                return self.send(400, b"", "text/plain")
            ans[k] = {"answer": b["a"], "ms": int(b["ms"]), "at": time.strftime("%Y-%m-%dT%H:%M:%S"), **({"x": b["x"], "y": b["y"]} if b["a"] == "n" else {})}
        else:
            return self.send(400, b"", "text/plain")
        tmp = ANSWERS.with_suffix(".tmp"); tmp.write_text(json.dumps(ans, indent=1)); os.replace(tmp, ANSWERS)
        self.send(200, b"{}", "application/json")


# ---------------------------------------------------------------- scoring the sitting
def sitting():
    """check the sitting; refuse (SystemExit) if an item is unanswered or a plant was accepted. -> (answers dict {(sid, c): {...}}, summary)."""
    if not ANSWERS.exists():
        sys.exit("REFUSED: no answers")
    meta = json.loads(ITEMS.read_text()); ans = json.loads(ANSWERS.read_text())
    items = meta["items"]
    todo = [w["n"] for w in items if str(w["n"]) not in ans]
    if todo:
        sys.exit(f"REFUSED: the sitting is unfinished ({len(todo)} of {len(items)} items without an answer)")
    bad = [w["n"] for w in items if w["plant"] and ans[str(w["n"])]["answer"] == "y"]
    if bad:
        sys.exit(f"REFUSED: {len(bad)} plant(s) accepted: the sitting is void and no corner is used")
    out = {}
    for w in items:
        if w["plant"]:
            continue
        a = ans[str(w["n"])]
        if a["answer"] == "y":
            pt = w["cand"]
        elif a["answer"] == "n":
            pt = [w["x0"] + a["x"], w["y0"] + a["y"]]
        else:
            pt = w["live"]
        out[(w["sid"], w["c"])] = dict(ed=w["ed"], name=w["name"], answer=a["answer"], corner=[round(pt[0], 2), round(pt[1], 2)], cand=w["cand"], live=w["live"], n=w["n"], groups=w["groups"], ms=a["ms"])
    pl = [w for w in items if w["plant"]]
    ms = [a["ms"] for a in ans.values()]
    summ = dict(real=len(out), plants=len(pl), plants_caught_n=sum(ans[str(w["n"])]["answer"] == "n" for w in pl), plants_s=sum(ans[str(w["n"])]["answer"] == "s" for w in pl), plants_accepted=0,
                answers={k: sum(v["answer"] == k for v in out.values()) for k in "yns"},
                ms_per_item=dict(median=statistics.median(ms), p90=sorted(ms)[int(0.9 * (len(ms) - 1))]),
                click_distance_px=dict(zip(("median", "max"), (lambda v: (round(statistics.median(v), 2), round(max(v), 2)) if v else (None, None))([math.dist(v["corner"], v["cand"]) for v in out.values() if v["answer"] == "n"]))))
    return out, summ


def score():
    out, summ = sitting()
    CORNERS_OUT.write_text(json.dumps(dict(summary=summ, corners={key(*k): v for k, v in out.items()}), indent=1))
    print(json.dumps(summ, indent=1))
    return out


# ---------------------------------------------------------------- rebuild: C2r and Br
def rebuild():
    ans = score()
    CF = F.cf()
    F.OUT = RB
    if RB.exists():
        shutil.rmtree(RB)
    for t in ("c2", "b"):
        for d in ("ready", "held"):
            (RB / t / d).mkdir(parents=True)
    shutil.copytree(R1 / "a", RB / "a")                       # A (Tuệ's round 1 answers) is unchanged: it is mark (e)'s yardstick
    shutil.copy(R1 / "v2-all.json", RB / "v2-all.json")
    ov = {"1": {key(s, c): v["corner"] for (s, c), v in ans.items() if v["ed"] == 1}, "2": {key(s, c): v["corner"] for (s, c), v in ans.items() if v["ed"] == 2}}
    (RB / "t-override.json").write_text(json.dumps(ov))
    summary = {}
    # ---- C2r: C2 (found corners) with the answers laid over; sheets C2 held or left out start from live
    live2, names2 = F.load_live2()
    found = F.found2()
    held1 = {r["id"] for r in json.loads((R1 / "build-c2.json").read_text()) if r.get("held") or r.get("skipped")}
    rows = []
    for sid, ann in sorted(live2.items()):
        mask = CF.mask_of(ann)
        mv = {}
        for c, p in zip(CORN, mask):
            a = ans.get((sid, c))
            tgt = a["corner"] if a else (None if sid in held1 else found[sid][c])
            if tgt is not None and math.dist(tgt, p) > 1e-9:
                mv[c] = (tgt[0] - p[0], tgt[1] - p[1])
        if not mv:
            continue
        new, outside, nm = F.rebuild(ann, mv)
        why = F.checks(ann, new, outside, nm, mv)
        (RB / "c2" / ("held" if why else "ready") / f"{sid}.json").write_text(json.dumps(new, ensure_ascii=False))
        rows.append(dict(id=sid, name=names2[sid], moves={c: [round(v[0], 2), round(v[1], 2)] for c, v in mv.items()}, held=why, answered=[c for c in CORN if (sid, c) in ans]))
    summary["c2r"] = dict(sheets=len(rows), ready=sum(not r["held"] for r in rows), held=[(r["name"], r["held"]) for r in rows if r["held"]], answered_corners=sum(v["ed"] == 2 for v in ans.values()))
    (RB / "build-c2r.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False))
    # ---- Br: B (A's moves + v2 within 1-6 px) with the answers laid over
    live1, names1 = F.load_live1()
    v2 = json.loads((RB / "v2-all.json").read_text())
    looked = F.looked_1st()
    listed = []
    rows = []
    for sid, ann in sorted(live1.items()):
        mask = CF.mask_of(ann)
        mv = F.moves_B(ann, sid, v2, looked, listed)
        for c, p in zip(CORN, mask):
            a = ans.get((sid, c))
            if not a:
                continue
            tgt = a["corner"]
            if a["answer"] == "s" or (a["answer"] == "n" and math.dist(tgt, p) <= NOISE_PX) or math.dist(tgt, p) < 1e-9:
                mv.pop(c, None)
            else:
                mv[c] = (tgt[0] - p[0], tgt[1] - p[1])
        if not mv:
            continue
        new, outside, nm = F.rebuild(ann, mv)
        why = F.checks(ann, new, outside, nm, mv)
        (RB / "b" / ("held" if why else "ready") / f"{sid}.json").write_text(json.dumps(new, ensure_ascii=False))
        rows.append(dict(id=sid, name=names1[sid], moves={c: [round(v[0], 2), round(v[1], 2)] for c, v in mv.items()}, held=why))
    summary["br"] = dict(sheets=len(rows), ready=sum(not r["held"] for r in rows), held=[(r["name"], r["held"]) for r in rows if r["held"]], answered_corners=sum(v["ed"] == 1 for v in ans.values()))
    (RB / "build-br.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False))
    (RB / "build-summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False))
    print(json.dumps(summary, indent=1, ensure_ascii=False), flush=True)
    import io, contextlib
    with contextlib.redirect_stdout(io.StringIO()):
        F.score()                                              # F.OUT = RB: candidates c2 (C2r), a (A), b (Br); writes RB/score.json
    sc = json.loads((RB / "score.json").read_text())
    marks(sc, summary)


def _b(ok):
    return "pass" if ok else "FAIL"


def marks(sc, summary):
    """marks (a)-(e) with the round 1 thresholds, read from rebuild/score.json. Round 2 is a repair: a pass here is not an independent result."""
    res = {}

    def a1(g, names):
        o, notes = True, []
        for nm in names:
            r = g.get(nm)
            if not r or not r.get("verdict_allowed", r.get("points", 0) >= 10):
                notes.append(f"{nm}: under 10 points, no verdict"); continue
            if "median_rise_m" not in r:
                continue
            ok = r["median_rise_m"] <= 10 and r["p90_rise_m"] <= 20 and not r.get("sheets_median_rise_over_50")
            o &= ok; notes.append(f"{nm}: median {r['median_rise_m']:+}, p90 {r['p90_rise_m']:+} m, sheets over +50: {len(r.get('sheets_median_rise_over_50', []))} ({_b(ok)})")
        return o, notes

    def joins(j):
        cp, sp = j["corner_pairs"], j["side_points"]
        fall = all(x["cand"]["median"] < x["live"]["median"] and x["cand"]["p90"] < x["live"]["p90"] for x in (cp, sp))
        return fall, cp["worse_over20"] == 0 and sp["worse_over20"] == 0, (f"corner pairs live {cp['live']['median']}/{cp['live']['p90']} -> {cp['cand']['median']}/{cp['cand']['p90']}, worse over 20 m: {cp['worse_over20']} (worst {cp['worst_rise_m']}); "
                                                                          f"side points {sp['live']['median']}/{sp['live']['p90']} -> {sp['cand']['median']}/{sp['cand']['p90']}, worse over 20 m: {sp['worse_over20']} (worst {sp['worst_rise_m']})")
    c = sc["c2"]
    ok1, n1 = a1(c["ground"], ["blind-561", "osm-r1", "osm-r2", "pooled blind+osm"])
    r2 = c["corner_clicks"]["round2"]
    ok2 = r2["median_rise_px"] <= 0.5 and r2["p90_rise_px"] <= 1.0
    fall, no20, txt = joins(c["joins"])
    res["C2r"] = {"a1": (ok1, n1), "a2": (ok2, [f"round 2 clicks: median {r2['median_rise_px']:+}, p90 {r2['p90_rise_px']:+} px; round 1 (development): {c['corner_clicks']['round1']['median_rise_px']:+} / {c['corner_clicks']['round1']['p90_rise_px']:+}"]),
                  "b": (fall, [txt]), "c": (no20, [txt]), "d": (not summary["c2r"]["held"], [str(summary["c2r"]["held"])])}
    f = sc["first_b"]
    ok1, n1 = a1(f["ground"], ["first-325 (7 Dec ground check)", "grid-test-325 (blind)", "pooled both sets"])
    fall, no20, txt = joins(f["joins_T1_tue_else_side_finder"])
    fall2, no20b, txt2 = joins(f["joins_T2_tue_else_v2"])
    e = f["b_vs_a_on_the_sheets_a_rebuilt"]
    oke = all(v["B_minus_A_median"] <= 10 and v["B_minus_A_p90"] <= 20 for v in e.values())
    res["Br"] = {"a1": (ok1, n1), "b": (fall and fall2, [txt, "T2: " + txt2]), "c": (no20 and no20b, [txt, "T2: " + txt2]), "d": (not summary["br"]["held"], [str(summary["br"]["held"])]),
                 "e": (oke, [f"{k}: B minus A median {v['B_minus_A_median']:+}, p90 {v['B_minus_A_p90']:+} m" for k, v in e.items()])}
    (RB / "marks.json").write_text(json.dumps({k: {m: dict(ok=v[0], notes=v[1]) for m, v in r.items()} for k, r in res.items()}, indent=1))
    print("\nROUND 2 (repair: Tuệ looked at the corners of the failing joins; a pass here is not independent). Round 1's fails stay fails.")
    for cand, r in res.items():
        print(f"--- {cand}")
        for m, (ok, notes) in r.items():
            print(f"  ({m}) {_b(ok)}")
            for n in notes:
                print("       ", n)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "page":
        port = int(sys.argv[2]) if len(sys.argv) > 2 else PORT
        print(f"http://localhost:{port}", flush=True); ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
    else:
        {"draw": draw, "score": score, "rebuild": rebuild}[cmd]()
