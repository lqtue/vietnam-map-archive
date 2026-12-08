#!/usr/bin/env python3
"""Stage 0 check page for the 25k test: Tuệ answers y/n on Claude's corner and lineage readings. Local only.

    python3 check_page_25k.py build   # items + planted wrong items (seeded) -> check-items.json, check-plants.json
    python3 check_page_25k.py serve   # http://127.0.0.1:8809, answers -> check-answers.json (atomic, at once)
    python3 check_page_25k.py report  # answers against the plant list (run after the sitting)
Needs the OCR venv for `build` (PIL, numpy, scipy). `serve` needs only the standard library.

One job per page. Keys: y right, n wrong (corner: then click the right spot, Enter saves; text: just no), v values wrong but
crosshair right (corner only), s can't tell, z undo, left/right move. About 10% of the items are planted wrong (crosshair on the
next frame line out, one digit changed, or two surveyor letters swapped). The plant list is in check-plants.json and is never
sent to the browser: /state carries what is shown and nothing else."""
import json, os, random, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

W = Path(__file__).resolve().parents[2] / "work/indochine-25k"
ITEMS, PLANTS, ANS = W / "check-items.json", W / "check-plants.json", W / "check-answers.json"
PORT = 8809
SEED, FRAC = "25k-stage0-plants-20261208", 0.10
CORNERS = ("NW", "NE", "SE", "SW")
DIGIT = {"3": "5", "5": "3", "7": "1", "1": "7"}


def fmt_lineage(lin, swap=None):
    """transcription lines for a lineage block; swap = (i, j) swaps the letters of two sectors (the plant)"""
    secs = [dict(s) for s in lin["sectors"]]
    if swap:
        i, j = swap; secs[i]["letter"], secs[j]["letter"] = secs[j]["letter"], secs[i]["letter"]
    rows = [f"{s['letter']}  {s['surveyor']}, {s['rank']}, {s['years']}" for s in secs]
    if lin.get("revision") and isinstance(lin["revision"], dict):
        rows.append("Revision: " + "; ".join(f"{s['letter']} {s['surveyor']}, {s['rank']}, {s['years']}" for s in lin["revision"]["sectors"]) + " | " + lin["revision"]["chief"])
    elif lin.get("revision"):
        rows.append("Revision: " + lin["revision"])
    rows.append("Chief: " + (lin["chief"] or "none printed"))
    if lin.get("geodesy"): rows.append("Geodesy: " + lin["geodesy"])
    rows.append("Edition: " + (lin["edition"] or "not printed"))
    if lin.get("hand_notes"): rows.append("Hand notes: " + "; ".join(lin["hand_notes"]))
    if lin.get("note"): rows.append("Note: " + lin["note"])
    return rows


def build():
    import numpy as np
    from PIL import Image
    from scipy.ndimage import grey_closing
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import corner_v3_25k as C
    import corner_hand_25k as Hd
    cards = json.loads((W / "cards.json").read_text())
    wins = {(w["slug"], w["corner"]): w for w in json.loads((W / "check-windows.json").read_text())["windows"]}
    prop = json.loads((W / "check-proposals.json").read_text())
    items = []
    for c in cards:
        for cn in CORNERS:
            w = wins[(c["slug"], cn)]; x, y = prop[str(w["i"])]
            v = c["corners"][cn]
            items.append({"kind": "corner", "draw": c["draw"], "slug": c["slug"], "corner": cn, "window": w["i"], "x": x, "y": y,
                          "img": f"/img/{w['i']}", "title": f"{c['draw']}/16 {c['name']}  ·  {cn} corner  ·  {c['frame']}",
                          "lon": v["lon"], "lat": v["lat"], "lon_src": v["lon_src"], "lat_src": v["lat_src"]})
        lin = c["lineage"]; has = bool(lin["sectors"])
        img = f"/img/L{c['draw']:02d}"
        items.append({"kind": "lineage", "draw": c["draw"], "slug": c["slug"], "img": img, "has_block": has,
                      "title": f"{c['draw']}/16 {c['name']}  ·  top-left margin (survey key)",
                      "rows": fmt_lineage(lin) if has else ["No survey block is printed on this half. Edition: " + (lin["edition"] or "not printed")]})
    # lineage pictures
    for c in cards:
        lin = json.loads((W / "cards.json").read_text())[c["draw"] - 1]["lineage"]
        n = c["draw"]; src = W / f"lineage/{n:02d}.jpg"
        spec = {"lach-truong": W / "lineage/09z.jpg"}.get(c["slug"])
        import cards_25k as K
        box = (K.L.get(c["slug"]) or {}).get("box")
        im = Image.open(spec or src).convert("RGB")
        if box: im = im.crop(box)
        elif not spec: im = im.crop((0, 40, 2000, 400))
        im.save(W / f"check-crops/L{n:02d}.jpg", quality=90)
    rng = random.Random(SEED)
    for i, it in enumerate(items): it["id"] = i
    pool = [it["id"] for it in items if it["kind"] == "corner" or it.get("has_block")]
    k = round(FRAC * len(items))
    while True:      # seeded rejection: no two plants within 3 items of each other, so they do not bunch up
        picks = sorted(rng.sample(pool, k))
        if all(b - a > 3 for a, b in zip(picks, picks[1:])): break
    plants = []
    for pid in picks:
        it = items[pid]
        if it["kind"] == "lineage":
            lin = cards[it["draw"] - 1]["lineage"]
            i, j = rng.sample(range(len(lin["sectors"])), 2)
            it["rows"] = fmt_lineage(lin, swap=(i, j))
            plants.append({"id": pid, "kind": "letter swap", "slug": it["slug"], "swapped": [lin["sectors"][i]["surveyor"], lin["sectors"][j]["surveyor"]],
                           "true": fmt_lineage(lin)[:len(lin["sectors"])], "shown": it["rows"][:len(lin["sectors"])]})
            continue
        kind = rng.choice(["crosshair", "value"])
        if kind == "value":
            cand = []
            for axis in ("lat", "lon"):
                s = it[axis]
                if not s or "," not in s: continue
                a, b = s.split(",", 1)
                for pos, ch in enumerate(b):
                    if ch in DIGIT: cand.append((axis, pos))
            if cand:
                axis, pos = rng.choice(cand); s = it[axis]; a, b = s.split(",", 1)
                new = a + "," + b[:pos] + DIGIT[b[pos]] + b[pos + 1:]
                plants.append({"id": pid, "kind": "value digit", "slug": it["slug"], "corner": it["corner"], "axis": axis, "true": s, "shown": new})
                it[axis] = new
                continue
        # crosshair on the next frame line out, 15-40 px away
        im = Image.open(Hd.crop_path(it["window"])).convert("L")
        g = np.asarray(im, float)
        top = np.maximum(grey_closing(g, size=(7, 1)) - g, grey_closing(g, size=(1, 7)) - g)
        thin = (top > 35) | (g < 110)
        C.MINLEN = 60
        V = [l[0] for l in C.lines(thin, 0)]; H = [l[0] for l in C.lines(thin, 1)]
        north, west = it["corner"][0] == "N", it["corner"][1] == "W"
        def out(vals, p, neg):
            c = [v for v in vals if 15 <= ((p - v) if neg else (v - p)) <= 40]
            return min(c, key=lambda v: abs(v - p)) if c else None
        nx, ny = out(V, it["x"], west), out(H, it["y"], north)
        if nx is None and ny is None:
            nx = it["x"] + (-25 if west else 25); ny = it["y"] + (-25 if north else 25)
        if nx is not None and ny is not None and ((nx - it["x"]) ** 2 + (ny - it["y"]) ** 2) ** .5 > 40:
            if abs(nx - it["x"]) > abs(ny - it["y"]): nx = None      # keep only the nearer axis: stays within 15-40 px
            else: ny = None
        nx = it["x"] if nx is None else nx; ny = it["y"] if ny is None else ny
        plants.append({"id": pid, "kind": "crosshair next line out", "slug": it["slug"], "corner": it["corner"], "true": [it["x"], it["y"]], "shown": [round(nx, 1), round(ny, 1)],
                       "off_px": round(((nx - it["x"]) ** 2 + (ny - it["y"]) ** 2) ** .5, 1)})
        it["x"], it["y"] = round(nx, 1), round(ny, 1)
    ITEMS.write_text(json.dumps(items, indent=1, ensure_ascii=False))
    PLANTS.write_text(json.dumps({"seed": SEED, "fraction": FRAC, "items": len(items), "method": "random.Random(seed).sample of eligible items (every corner item, every lineage item with a block), resampled until no two plants are within 3 items; kind drawn per item; crosshair plants sit 15-40 px out on the next frame line",
                                  "planted": plants}, indent=1, ensure_ascii=False))
    print(len(items), "items;", len(plants), "planted ->", PLANTS.name)


PAGE = r"""<!doctype html><html><head><meta charset="utf-8"><title>Check</title><style>
body{font:16px system-ui;margin:14px;background:#f4f4f0;color:#111}#bar{display:flex;gap:18px;align-items:baseline;flex-wrap:wrap}
#pos{font-weight:bold}#ttl{font-size:19px;margin:6px 0}
#wrap{position:relative;display:inline-block;border:1px solid #999;cursor:default;line-height:0}
#img{display:block;max-width:calc(100vw - 40px);image-rendering:auto}
.mk{position:absolute;pointer-events:none}.red{background:rgba(220,0,0,.85)}.grn{background:rgba(0,140,0,.9)}
#txt{font:20px ui-monospace,Menlo,monospace;margin:10px 0;white-space:pre-wrap;line-height:1.35}
.k{font:13px ui-monospace,monospace;background:#ddd;padding:1px 5px;border-radius:3px}#msg{color:#a00;font-weight:bold}
.src{font:13px system-ui;color:#555}</style></head><body>
<div id="bar"><span id="pos"></span><span id="saved"></span><span id="msg"></span></div>
<div id="ttl"></div>
<div id="wrap"><img id="img" draggable="false"><div class="mk red" id="rv"></div><div class="mk red" id="rv2"></div><div class="mk red" id="rh"></div><div class="mk red" id="rh2"></div>
<div class="mk grn" id="gv"></div><div class="mk grn" id="gh"></div></div>
<div id="txt"></div>
<div id="keys"></div>
<script>
let S=[],k=0,t0=0,click=null,mode='view';const $=i=>document.getElementById(i);
async function load(){S=await(await fetch('/state')).json();k=S.findIndex(o=>!o.a);if(k<0)k=0;show()}
function scale(){const im=$('img');return im.clientWidth/im.naturalWidth}
function place(el,l,t,w,h){el.style.left=l+'px';el.style.top=t+'px';el.style.width=w+'px';el.style.height=h+'px';el.style.display='block'}
function arms(cx,cy,a,b,c){ // cross with a gap, in screen px
 place($(a[0]),cx,cy-30,1,61);place($(a[1]),cx,cy,0,0);place($(b[0]),cx-30,cy,61,1);place($(b[1]),cx,cy,0,0)}  // solid cross, no gap (Tuệ, 8 Dec)
function marks(){const o=S[k];['rv','rv2','rh','rh2','gv','gh'].forEach(i=>$(i).style.display='none');
 if(o.kind!='corner')return;const s=scale();
 if(mode!='click'||!click)arms(o.x*s,o.y*s,['rv','rv2'],['rh','rh2']);
 if(click){place($('gv'),click[0]*s,click[1]*s-14,1,28);place($('gh'),click[0]*s-14,click[1]*s,28,1)}}
function show(){const o=S[k];mode='view';click=null;$('msg').textContent='';
 if(!o){$('ttl').textContent='all done';$('txt').textContent='';return}
 $('pos').textContent=(k+1)+' / '+S.length+'  ('+S.filter(x=>x.a).length+' answered)';
 $('saved').textContent=o.a?'saved: '+o.a:'';$('ttl').textContent=o.title;
 $('img').style.width=o.kind=='corner'?'960px':'auto';$('img').onload=marks;$('img').src=o.img+'?v='+o.id;
 if(o.kind=='corner'){const f=(a,s)=>a?a+'   ['+s+']':'not printed on this sheet';
  $('txt').textContent='corner values as I read them\nlon  '+f(o.lon,o.lon_src)+'\nlat  '+f(o.lat,o.lat_src);
  $('keys').innerHTML='<span class=k>y</span> crosshair on the neatline corner and values right &nbsp; <span class=k>n</span> crosshair wrong (then click the right spot, Enter) &nbsp; <span class=k>v</span> values wrong, crosshair right &nbsp; <span class=k>s</span> can\'t tell &nbsp; <span class=k>z</span> undo &nbsp; <span class=k>&larr;</span><span class=k>&rarr;</span> move'}
 else{$('txt').textContent=o.rows.join('\n');
  $('keys').innerHTML='<span class=k>y</span> my reading matches the image &nbsp; <span class=k>n</span> it does not &nbsp; <span class=k>s</span> can\'t tell &nbsp; <span class=k>z</span> undo &nbsp; <span class=k>&larr;</span><span class=k>&rarr;</span> move'}
 t0=performance.now();marks()}
async function put(a,x,y){const o=S[k];const b={id:o.id,a:a,secs:(performance.now()-t0)/1000};if(x!=null){b.x=x;b.y=y}
 await fetch('/ans',{method:'POST',body:JSON.stringify(b)});o.a=a;if(k<S.length-1)k++;show()}
$('wrap').addEventListener('click',e=>{if(mode!='click')return;const r=$('img').getBoundingClientRect(),s=scale();click=[(e.clientX-r.left)/s,(e.clientY-r.top)/s];marks()});
document.onkeydown=e=>{const o=S[k];if(!o)return;
 if(mode=='click'){if(e.key=='Enter'){if(!click){$('msg').textContent='click the right spot first';return}put('n',Math.round(click[0]*10)/10,Math.round(click[1]*10)/10)}
  else if(e.key=='Escape'){mode='view';click=null;$('msg').textContent='';marks()}return}
 if(e.key=='y')put('y');else if(e.key=='s')put('s');
 else if(e.key=='n'){if(o.kind=='corner'){mode='click';click=null;$('msg').textContent='click the right corner on the image, then Enter (Esc = cancel)';marks()}else put('n')}
 else if(e.key=='v'&&o.kind=='corner')put('v');
 else if(e.key=='z'){k=Math.max(0,k-1);S[k].a=null;fetch('/ans',{method:'POST',body:JSON.stringify({id:S[k].id,a:null,secs:0})});show()}
 else if(e.key=='ArrowRight'&&k<S.length-1){k++;show()}else if(e.key=='ArrowLeft'&&k>0){k--;show()}};
window.onresize=marks;load()</script></body></html>"""


class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def send(self, code, body, ct):
        self.send_response(code); self.send_header("Content-Type", ct); self.send_header("Cache-Control", "no-store")
        self.end_headers(); self.wfile.write(body)

    def do_GET(self):
        p = self.path.split("?")[0]
        if p == "/":
            return self.send(200, PAGE.encode(), "text/html; charset=utf-8")
        if p == "/state":
            items = json.loads(ITEMS.read_text()); ans = json.loads(ANS.read_text()) if ANS.exists() else {}
            only = os.environ.get("CHECK_ONLY")          # one kind per sitting (Tuệ, 8 Dec): corner now, lineage later
            if only: items = [it for it in items if it["kind"] == only]
            keep = ("id", "kind", "title", "img", "x", "y", "lon", "lat", "lon_src", "lat_src", "rows")
            return self.send(200, json.dumps([{**{k: it[k] for k in keep if k in it}, "a": (ans.get(str(it["id"])) or {}).get("answer")} for it in items], ensure_ascii=False).encode(), "application/json")
        if p.startswith("/img/"):
            name = p[5:]
            if not name.replace("L", "").isdigit(): return self.send(404, b"", "text/plain")
            f = W / "check-crops" / (f"{name}.jpg" if name.startswith("L") else f"{name}.png")
            if not f.exists() and not name.startswith("L"): f = W / "corner-crops" / f"{name}.png"
            if not f.exists(): return self.send(404, b"", "text/plain")
            return self.send(200, f.read_bytes(), "image/jpeg" if f.suffix == ".jpg" else "image/png")
        self.send(404, b"", "text/plain")

    def do_POST(self):
        b = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        ans = json.loads(ANS.read_text()) if ANS.exists() else {}
        key = str(int(b["id"]))
        if b["a"] is None: ans.pop(key, None)
        elif b["a"] in ("y", "n", "v", "s"):
            ans[key] = {"answer": b["a"], "secs": round(float(b["secs"]), 1), "at": time.strftime("%Y-%m-%dT%H:%M:%S"),
                        **({"x": b["x"], "y": b["y"]} if b.get("x") is not None else {})}
        else:
            return self.send(400, b"", "text/plain")
        tmp = ANS.with_suffix(".tmp"); tmp.write_text(json.dumps(ans, indent=1)); os.replace(tmp, ANS)
        self.send(200, b"{}", "application/json")


def report():
    pl = json.loads(PLANTS.read_text())["planted"]; ans = json.loads(ANS.read_text())
    items = json.loads(ITEMS.read_text())
    out = {"planted": len(pl), "answered": 0, "accepted_wrong(y)": 0, "caught": 0, "cant_tell": 0, "rows": []}
    for p in pl:
        a = (ans.get(str(p["id"])) or {}).get("answer")
        out["rows"].append({"id": p["id"], "kind": p["kind"], "slug": p["slug"], "answer": a})
        if a: out["answered"] += 1
        if a == "y": out["accepted_wrong(y)"] += 1
        elif a in ("n", "v"): out["caught"] += 1
        elif a == "s": out["cant_tell"] += 1
    n_ans = sum(1 for i in items if str(i["id"]) in ans)
    unplanted_n = sum(1 for i in items if str(i["id"]) in ans and i["id"] not in {p["id"] for p in pl} and ans[str(i["id"])]["answer"] in ("n", "v"))
    out.update(items=len(items), answered_all=n_ans, unplanted_marked_wrong=unplanted_n)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "build": build()
    elif cmd == "report": report()
    elif cmd == "serve":
        print(f"http://127.0.0.1:{PORT}"); ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
