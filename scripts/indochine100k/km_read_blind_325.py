#!/usr/bin/env python3
"""Blind typing check of the printed corner km that were read by a model (1st edition, series 325).
Rule (committed before the draw): docs/research/km-read-blind-325.md. Everything under
work/indochine-100k/km-read-blind-325/ is local only (third-party map crops, answers); the folder ignores itself.

    python3 km_read_blind_325.py count            # the population, counted from the files
    python3 km_read_blind_325.py draw             # sample + plants + crops (once; refuses to run twice)
    python3 km_read_blind_325.py plant            # edit the 4 plant crops (once, after the draw)
    python3 km_read_blind_325.py serve [port]     # the typing page, default 8811 (answers -> answers.json)
    python3 km_read_blind_325.py score            # the scorer, reads answers.json and key.json
    python3 km_read_blind_325.py selftest         # scorer on made-up answers, writes nothing outside a temp dir

The page shows only a crop. It never gets a model value, a sheet, a name, a cell or a file name.
"""
import hashlib
import json
import math
import os
import random
import sys
import tempfile
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
ROOT = HERE.parents[2] / "work/indochine-100k"
OUT = ROOT / "km-read-blind-325"
SEED = 20261209           # sample: SEED; plants: SEED + 1; page order: SEED + 2
N_SAMPLE, N_PLANT = 40, 4
CW, CH = 37.5, 50.0       # half-sheet width and height, km
BOX = {"top left": (-140, -90, 400, 130), "top right": (-260, -90, 400, 140)}   # half px: dx, dy, w, h (printkm_325.py)
# Sheets printed on the 700 W / 1000 S false origin: the printed number is the Bonne km plus (700, 1000)
# (checked on Muong Hun Xieng Hung (W): Bonne -375 / 550 prints 325 / 1550). Named in place-61-325.md.
FALSE_ORIGIN = {"Borikhane (W)", "Borikhane (E)", "Battambang (E)"}


def clean(n):
    return " ".join(n.split())


def population():
    """One unit per sheet whose cell stands on corner km read by the model: the 140 of the printed-km check
    (96 on-grid live + 44 moved) and the 12 of the name check. The crop is the corner that prints the km
    (top right on E sheets, top left on W and whole sheets). `expect` = the km the model accepted
    (the final cell, so Kralanh (W) is its printed cell and not the old one)."""
    import printkm_325 as P
    pc = {r["id"]: r for r in json.loads((ROOT / "offgrid-325/placed-cells.json").read_text())}
    rows = [(i, n, tuple(c), s, f) for i, n, c, s, f in P.todo()]
    fr = {}
    for f, k in [("offgrid-325/found-snapped.json", None), ("v3-test-325/points.json", "sheets"), ("offgrid-325/click/points.json", "sheets")]:
        d = json.loads((ROOT / f).read_text())
        fr.update({a: b["frame"] for a, b in (d[k] if k else d).items() if b.get("frame")})
    for s in json.loads((ROOT / "offgrid-325/names/list.json").read_text())["sheets"]:
        rows.append((s["sheet"], s["name"], tuple(pc[s["sheet"]]["cell"]), "names", fr[s["sheet"]]))
    out = []
    for sid, name, cell, src, f in rows:
        cell = pc[sid]["cell"]
        half = pc[sid]["half"]
        corner = "top right" if half == "E" else "top left"
        x = cell[0] + (CW if corner == "top right" else 0)
        y = cell[1] + CH
        if clean(name) in {clean(a) for a in FALSE_ORIGIN}:
            ex = [round(x + 700, 2), round(y + 1000, 2)]
        else:
            ex = [round(abs(x), 2), round(abs(y), 2)]
        out.append(dict(id=sid, name=name, cell=cell, half=half, src=src, corner=corner, expect=ex, frame=f))
    return sorted(out, key=lambda r: r["id"])


def crop(u):
    """The 400 x 130/140 half-pixel crop around the frame corner: the file the model's contact sheet was cut from."""
    import printkm_325 as P
    from PIL import Image
    c = u["corner"]
    if u["src"] == "on-grid":
        p = P.K / f"{u['id']}.{c.replace(' ', '_')}.jpg"
        return Image.open(p).convert("RGB")
    return P.crop(u["id"], u["src"], u["frame"], c)


def draw():
    if (OUT / "draw.json").exists():
        sys.exit("draw.json exists: the draw is made once")
    pop = population()
    rng = random.Random(SEED)
    sample = rng.sample(pop, N_SAMPLE)
    ids = {u["id"] for u in sample}
    rest = [u for u in pop if u["id"] not in ids]
    plants = random.Random(SEED + 1).sample(rest, N_PLANT)
    items = [dict(u, kind="sample") for u in sample] + [dict(u, kind="plant") for u in plants]
    random.Random(SEED + 2).shuffle(items)
    (OUT / "crops").mkdir(parents=True, exist_ok=True)
    key = []
    for n, u in enumerate(items):
        fn = f"c{n:02d}.jpg"
        crop(u).save(OUT / "crops" / fn, quality=92)
        key.append(dict(i=n, file=fn, id=u["id"], name=u["name"], cell=u["cell"], corner=u["corner"], kind=u["kind"], expect=u["expect"]))
    (OUT / "key.json").write_text(json.dumps(key, indent=1, ensure_ascii=False))
    (OUT / "draw.json").write_text(json.dumps(dict(seed=SEED, population=len(pop), sample=[u["id"] for u in sample],
                                                   plants=[u["id"] for u in plants], order=[k["id"] for k in key]), indent=1))
    (OUT / "answers.json").write_text(json.dumps([dict(i=k["i"]) for k in key], indent=1))
    print(f"population {len(pop)}; sample {len(sample)}; plants {len(plants)}; crops in {OUT / 'crops'}")
    print("sha256 draw.json", hashlib.sha256((OUT / "draw.json").read_bytes()).hexdigest())
    print("sha256 key.json ", hashlib.sha256((OUT / "key.json").read_bytes()).hexdigest())


# Plants: in two pairs of plant crops, one printed number is swapped between the two crops (a patch cut from the
# other sheet's crop, colour-matched), so each crop shows a value that no model read. Boxes are (x0, y0, x1, y1) in
# crop pixels, chosen by eye on the 3x enlarged crops after the draw. `idx` 0 = the x value (written across on a W
# top-left crop), 1 = the y value (written up the side).
PLANT_SWAPS = [
    dict(a="Gia Ray (W)", b="Phong - Thô (W)", idx=0, box_a=(76, 62, 122, 84), box_b=(76, 66, 122, 88)),
    dict(a="Bac - Kan (E)", b="Vinh (E)", idx=1, box_a=(262, 18, 288, 70), box_b=(262, 18, 288, 70)),
]


def plant():
    """Edit the four plant crops (once). Originals kept in crops/orig/; the new truth goes into key.json."""
    from PIL import Image
    import numpy as np
    key = json.loads((OUT / "key.json").read_text())
    if any("edit" in k for k in key):
        sys.exit("plants already edited")
    by = {clean(k["name"]): k for k in key if k["kind"] == "plant"}
    (OUT / "crops/orig").mkdir(exist_ok=True)
    for sw in PLANT_SWAPS:
        A, B = by[clean(sw["a"])], by[clean(sw["b"])]
        ia, ib = (Image.open(OUT / "crops" / k["file"]).convert("RGB") for k in (A, B))
        for k, im in ((A, ia), (B, ib)):
            im.save(OUT / "crops/orig" / k["file"], quality=95)
        pa, pb = ia.crop(sw["box_a"]), ib.crop(sw["box_b"])

        def paper(im):   # the paper colour: median of the brightest 40% of pixels, per channel
            a = np.asarray(im).reshape(-1, 3).astype(float)
            lum = a.mean(1)
            return np.median(a[lum >= np.quantile(lum, 0.6)], 0)
        ca, cb = paper(pa), paper(pb)

        def tint(p, src, dst):
            return Image.fromarray(np.clip(np.asarray(p).astype(float) * dst / src, 0, 255).astype("uint8"))
        ia.paste(tint(pb, cb, ca), sw["box_a"][:2])
        ib.paste(tint(pa, ca, cb), sw["box_b"][:2])
        ia.save(OUT / "crops" / A["file"], quality=92)
        ib.save(OUT / "crops" / B["file"], quality=92)
        A["expect"][sw["idx"]], B["expect"][sw["idx"]] = B["expect"][sw["idx"]], A["expect"][sw["idx"]]
        A["edit"] = B["edit"] = dict(kind="number swapped between two plant crops", idx=sw["idx"])
    (OUT / "key.json").write_text(json.dumps(key, indent=1, ensure_ascii=False))
    print("sha256 key.json ", hashlib.sha256((OUT / "key.json").read_bytes()).hexdigest())
    for k in key:
        if k["kind"] == "plant":
            print(k["i"], k["name"], "truth", k["expect"])


# ---------------------------------------------------------------- the page
PAGE = r"""<!doctype html><html><head><meta charset="utf-8"><title>Corner km</title>
<style>
body{font:16px system-ui;margin:16px;background:#f4f4f0;color:#111}
#wrap{display:inline-block;border:1px solid #999;background:#fff;line-height:0}
#img{width:min(96vw,1200px);image-rendering:auto}
input{font:26px ui-monospace,monospace;width:8em;padding:4px}
#bar{margin:10px 0;display:flex;gap:16px;align-items:center;flex-wrap:wrap}
.k{font:13px ui-monospace,monospace;background:#ddd;padding:1px 5px;border-radius:3px}
#msg{color:#a00}
</style></head><body>
<div id="bar"><b id="pos"></b><span id="done"></span></div>
<div id="wrap"><img id="img"></div>
<div id="bar"><input id="t" autocomplete="off" placeholder="across  up">
<span><span class="k">Enter</span> save</span>
<span><span class="k">u</span> can't read</span><span><span class="k">n</span> no km label in the crop</span>
<span><span class="k">←</span><span class="k">→</span> move</span><span id="prev"></span><span id="msg"></span></div>
<p style="max-width:62em;font-size:14px;color:#444">Each crop shows a frame corner. Near it two numbers are printed with a K
(for kilometres): one written across, one written up the side. Type both numbers as printed, the one written across first,
then the one written up the side, with a space between. Decimals occur (37.5, 112.5). Type what you see, not what you expect. Press <b>u</b> if you cannot read either number,
<b>n</b> if no km label is in the crop. The page does not know or show any expected value.</p>
<script>
let S=[],k=0,t0=0,busy=false;
const $=id=>document.getElementById(id);
async function load(){S=await (await fetch('/state')).json();k=S.findIndex(o=>!o.status);if(k<0)k=0;show();}
function show(){const o=S[k];$('img').src='/img/'+o.i;$('pos').textContent=(k+1)+' / '+S.length;
$('done').textContent=S.filter(o=>o.status).length+' answered';
$('prev').textContent=o.status?('saved: '+(o.status=='typed'?o.text:o.status)):'';$('t').value='';$('msg').textContent='';
$('t').focus();t0=performance.now();}
function parse(s){const m=s.trim().replace(/[,;]/g,' ').split(/\s+/);if(m.length!=2)return null;
const v=m.map(Number);if(v.some(x=>!isFinite(x)||x<0))return null;return v;}
async function save(status,text,vals){if(busy)return;busy=true;try{await save1(status,text,vals);}finally{busy=false;}}
async function save1(status,text,vals){const o=S[k];const body={i:o.i,status,secs:(performance.now()-t0)/1000};
if(status=='typed'){body.text=text;body.vals=vals;}
const r=await fetch('/save',{method:'POST',body:JSON.stringify(body)});if(!r.ok){$('msg').textContent='save failed';return;}
Object.assign(o,{status,text:body.text});if(k<S.length-1)k++;show();}
$('t').addEventListener('keydown',e=>{const v=$('t').value;
if(e.key=='Enter'){e.preventDefault();const p=parse(v);if(!p){$('msg').textContent='type two numbers, across then up, with a space';return;}save('typed',v,p);}
else if(!v&&e.key=='u'){e.preventDefault();save('unreadable');}
else if(!v&&e.key=='n'){e.preventDefault();save('nolabel');}
else if(!v&&e.key=='ArrowLeft'&&k>0){k--;show();}
else if(!v&&e.key=='ArrowRight'&&k<S.length-1){k++;show();}});
load();
</script></body></html>"""


def load_answers():
    return json.loads((OUT / "answers.json").read_text())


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
        if self.path == "/":
            return self.send(200, PAGE.encode(), "text/html; charset=utf-8")
        if self.path == "/state":    # index, status and the person's own typing only
            st = [{"i": o["i"], "status": o.get("status"), "text": o.get("text")} for o in load_answers()]
            return self.send(200, json.dumps(st).encode(), "application/json")
        if self.path.startswith("/img/"):
            i = int(self.path[5:])
            return self.send(200, (OUT / "crops" / f"c{i:02d}.jpg").read_bytes(), "image/jpeg")   # opaque names, no sheet
        self.send(404, b"", "text/plain")

    def do_POST(self):
        if self.path != "/save":
            return self.send(404, b"", "text/plain")
        b = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        data = load_answers()
        o = data[int(b["i"])]
        if b["status"] not in ("typed", "unreadable", "nolabel"):
            return self.send(400, b"", "text/plain")
        for f in ("status", "text", "vals", "secs", "at"):
            o.pop(f, None)
        o["status"], o["secs"], o["at"] = b["status"], round(float(b["secs"]), 1), time.strftime("%Y-%m-%dT%H:%M:%S")
        if b["status"] == "typed":
            vals = [float(v) for v in b["vals"]]
            if len(vals) != 2:
                return self.send(400, b"", "text/plain")
            o["text"], o["vals"] = b["text"], vals
        tmp = (OUT / "answers.json").with_suffix(".tmp")
        tmp.write_text(json.dumps(data, indent=1))
        os.replace(tmp, OUT / "answers.json")
        self.send(200, b"{}", "application/json")


def serve():
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 8811
    print(f"http://localhost:{port}  (answers -> {OUT / 'answers.json'})")
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()


# ---------------------------------------------------------------- the scorer
def cp_upper(k, n, conf=0.95):
    """One-sided Clopper-Pearson upper bound for k of n: the p where P(X <= k) = 1 - conf (bisection, no scipy)."""
    if n == 0:
        return 1.0
    if k >= n:
        return 1.0
    lo, hi = 0.0, 1.0
    for _ in range(80):
        p = (lo + hi) / 2
        cdf = sum(math.comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(k + 1))
        lo, hi = (p, hi) if cdf > 1 - conf else (lo, p)
    return (lo + hi) / 2


def agree(typed, expect):
    """-> 'agree', 'swapped' (right numbers, other order) or 'disagree'."""
    t = [round(v, 2) for v in typed]
    e = [round(v, 2) for v in expect]
    if t == e:
        return "agree"
    if t == e[::-1]:
        return "swapped"
    return "disagree"


def score(key_path=None, ans_path=None, quiet=False):
    key = json.loads((key_path or OUT / "key.json").read_text())
    ans = json.loads((ans_path or OUT / "answers.json").read_text())
    done = [a for a in ans if a.get("status")]
    res = dict(answered=len(done), of=len(key))
    if len(done) < len(key):
        res["incomplete"] = True
        print(f"incomplete: {len(done)} of {len(key)} answered") if not quiet else None
        return res
    kd = {k["i"]: k for k in key}
    S = dict(agree=[], swapped=[], disagree=[], unreadable=[], nolabel=[])
    P = dict(right=[], wrong=[], unreadable=[])
    for a in ans:
        k = kd[a["i"]]
        st = a["status"]
        if k["kind"] == "plant":
            if st != "typed":
                P["unreadable"].append(k["i"])
            elif agree(a["vals"], k["expect"]) == "agree":
                P["right"].append(k["i"])
            else:
                P["wrong"].append((k["i"], a["vals"], k["expect"]))
            continue
        if st == "typed":
            S[agree(a["vals"], k["expect"])].append(k["i"])
        else:
            S["unreadable" if st == "unreadable" else "nolabel"].append(k["i"])
    n_s = sum(len(v) for v in S.values())
    readable = len(S["agree"]) + len(S["swapped"]) + len(S["disagree"])
    bad = len(S["disagree"])
    secs = sorted(a.get("secs", 0) for a in ans)
    res.update(sample=n_s, readable=readable, agree=len(S["agree"]), swapped=len(S["swapped"]), disagree=bad,
               unreadable=len(S["unreadable"]), nolabel=len(S["nolabel"]),
               bound_readable=round(cp_upper(bad, readable), 4),
               bound_strict=round(cp_upper(bad + len(S["unreadable"]) + len(S["nolabel"]), n_s), 4),
               plants_right=len(P["right"]), plants_wrong=len(P["wrong"]), plants_unreadable=len(P["unreadable"]),
               median_secs=secs[len(secs) // 2] if secs else None, disagreements=[dict(name=kd[i]["name"], model=kd[i]["expect"], typed=ans[i]["vals"], third_look=ans[i].get("third")) for i in S["disagree"]])
    # pass mark (rule): readable >= 36, disagree <= 1, plants all right; a plant miss voids the check
    res["plants_ok"] = len(P["right"]) == N_PLANT
    res["verdict"] = ("VOID (plant missed: typing not trusted)" if not res["plants_ok"] else
                      "PASS" if readable >= 36 and bad <= 1 else
                      "FAIL" if bad > 1 else "INCONCLUSIVE (fewer than 36 readable)")
    if not quiet:
        print(json.dumps(res, indent=1, ensure_ascii=False))
        for p in P["wrong"]:
            print("plant miss:", p)
    return res


def selftest():
    """Scorer on made-up answers in a temp dir. Also checks the bound arithmetic."""
    assert abs(cp_upper(0, 40) - (1 - 0.05 ** (1 / 40))) < 1e-6
    key = [dict(i=i, file=f"c{i:02d}.jpg", id=str(i), name=f"s{i}", cell=[0, 0], corner="top left",
                kind="plant" if i >= 40 else "sample", expect=[75.0, 50.0]) for i in range(44)]
    ans = [dict(i=i, status="typed", vals=[75.0, 50.0], secs=1.5) for i in range(44)]
    ans[3]["vals"] = [50.0, 75.0]              # swapped
    ans[5]["vals"] = [75.0, 450.0]             # disagree
    ans[7] = dict(i=7, status="unreadable", secs=2)
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "k.json").write_text(json.dumps(key))
        (Path(d) / "a.json").write_text(json.dumps(ans))
        r = score(Path(d) / "k.json", Path(d) / "a.json", quiet=True)
    assert (r["agree"], r["swapped"], r["disagree"], r["unreadable"]) == (37, 1, 1, 1), r
    assert r["readable"] == 39 and r["verdict"] == "PASS", r   # 39 >= 36 readable, 1 disagreement
    print("selftest ok", r["verdict"], r["bound_readable"], r["bound_strict"])


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "count":
        pop = population()
        import collections
        print("population", len(pop), dict(collections.Counter(u["src"] for u in pop)), dict(collections.Counter(u["corner"] for u in pop)))
        print("false origin:", [u["name"] for u in pop if clean(u["name"]) in {clean(a) for a in FALSE_ORIGIN}])
    else:
        {"draw": draw, "plant": plant, "serve": serve, "score": score, "selftest": selftest}[cmd]()
