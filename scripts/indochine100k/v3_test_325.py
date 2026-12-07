#!/usr/bin/env python3
"""1st edition (series 325): blind test of corner finder v3 on 15 off-grid live sheets.
Rule: docs/research/place-61-325.md ('Corner finder v3'). The click page is aimed only by the median frame place of the
51 clicked sheets (never by a finder). Nothing is written to the site.

    VMA_TILES_R2=1 python3 v3_test_325.py fetch    # half-size pictures, tiles host only
    python3 v3_test_325.py serve                   # http://127.0.0.1:8818
    python3 v3_test_325.py score                   # once"""
import json, os, sys, io, datetime, shutil
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
ROOT = HERE.parents[2] / "work/indochine-100k"
T = ROOT / "v3-test-325"
PICS = T / "pictures"
PORT, VIEW = 8818, 800
CORNERS = ["top left", "top right", "bottom right", "bottom left"]


def draw():
    return json.loads((T / "draw.json").read_text())


def live():
    return json.loads((ROOT / "first-325/live.json").read_text())


def fetch():
    assert os.environ.get("VMA_TILES_R2") == "1", "set VMA_TILES_R2=1"
    import requests
    sys.path.insert(0, str(HERE.parents[2] / "work/core"))
    from vma_core import iiif as I
    real, count = requests.get, [0]

    def only(url, *a, **k):
        assert url.startswith("https://tiles.maparchive.vn/"), f"refused: {url}"
        count[0] += 1
        return real(url, *a, **k)
    requests.get = only
    get = I._vma_get

    def only_s(url, *a, **k):
        assert url.startswith("https://tiles.maparchive.vn/"), f"refused: {url}"
        return get(url, *a, **k)
    I._vma_get = only_s
    PICS.mkdir(parents=True, exist_ok=True)
    base = {s["id"]: s["iiif_image"] for s in live()["first"]}
    for n, r in enumerate(draw()["sheets"], 1):
        sid, out = r["sheet"], PICS / f"{r['sheet']}.jpg"
        have = ROOT / "first-325/pictures" / f"{sid}.jpg"
        info = I.get_image_info(base[sid])
        w, h = info["width"], info["height"]
        if not out.exists():
            if have.exists() and abs(__import__("PIL.Image").Image.open(have).width - w / 2) <= 2:
                shutil.copy(have, out)
            else:
                st = {}
                im = I.fetch_crop_level0(base[sid], 0, 0, w, h, w // 2, stats=st, max_workers=6)
                assert st.get("coverage") == 1.0, (sid, st)
                im.convert("RGB").save(out, quality=90)
        (PICS / f"{sid}.size").write_text(json.dumps([w, h]))
        print(f"{n} | {r['name']} | requests so far: {count[0]}", flush=True)


def margins():
    """Median frame place of the 51 clicked sheets, as a share of picture width/height: (left, top, right, bottom)."""
    W = ROOT / "place-61-325"
    P = json.loads((W / "points.json").read_text())["sheets"]
    v = []
    for s, r in P.items():
        f = r.get("frame", {})
        if len(f) < 4:
            continue
        w, h = (x // 2 for x in json.loads((W / "pictures" / f"{s}.size").read_text()))
        v.append([f["top left"][0] / w, f["top left"][1] / h, f["bottom right"][0] / w, f["bottom right"][1] / h])
    return np.median(np.array(v), 0)


PAGE = """<!doctype html><meta charset=utf-8><title>corners</title>
<style>body{font:15px system-ui;margin:10px;background:#f4f1ea}#v{position:relative;display:inline-block;vertical-align:top}
#big{cursor:crosshair;border:1px solid #999}#th{position:fixed;top:10px;right:10px;border:1px solid #999;cursor:pointer;background:#fff}
.k{background:#222;color:#fff;padding:1px 6px;border-radius:3px}#box{position:absolute;border:2px solid #e00;pointer-events:none}</style>
<h3 id=t></h3>
<p>Click the <b id=c></b> corner of the map frame: the innermost corner where the map drawing starts (inside the thick
double line and the barred band). Not visible here? Click the small picture to move. <span class=k>n</span> cannot see it
&nbsp;<span class=k>u</span> undo <span id=x></span></p>
<div id=v><img id=big width=800 height=800></div><div id=th><img id=ti><div id=box></div></div>
<script>
let s=null,cx=0,cy=0;
function load(){fetch('/state').then(r=>r.json()).then(d=>{s=d;if(d.done){document.getElementById('t').textContent='All done. Thank you.';
 document.getElementById('big').style.display='none';document.getElementById('th').style.display='none';return}
 document.getElementById('t').textContent=`${d.name} · corner ${d.k} of ${d.of} · ${d.left} sheets left (this one included)`;
 document.getElementById('c').textContent=d.corner;
 document.getElementById('x').innerHTML=d.extra?' &nbsp;<b>Extra corner:</b> click any other corner where the frame turns (step corners), one at a time; <span class=k>d</span> no more extra corners':'';cx=d.aim[0];cy=d.aim[1];draw();
 document.getElementById('ti').src='/thumb?id='+d.id})}
function draw(){const x0=Math.round(cx-400),y0=Math.round(cy-400);s.x0=x0;s.y0=y0;
 document.getElementById('big').src=`/crop?id=${s.id}&x=${x0}&y=${y0}`;
 const k=s.tw/s.size[0],b=document.getElementById('box');b.style.left=(x0*k)+'px';b.style.top=(y0*k)+'px';b.style.width=(800*k)+'px';b.style.height=(800*k)+'px'}
document.getElementById('big').onclick=e=>{const r=e.target.getBoundingClientRect();
 post({id:s.id,corner:s.corner,xy:[s.x0+e.clientX-r.left,s.y0+e.clientY-r.top]})};
document.getElementById('ti').onclick=e=>{const r=e.target.getBoundingClientRect(),k=s.size[0]/r.width;cx=(e.clientX-r.left)*k;cy=(e.clientY-r.top)*k;draw()};
function post(b){fetch('/click',{method:'POST',body:JSON.stringify(b)}).then(load)}
document.onkeydown=e=>{const k=e.key.toLowerCase();if(!s||s.done)return;
 if(k==='n')post({id:s.id,corner:s.corner,xy:null});if(k==='d'&&s.extra)post({id:s.id,extras_done:true});if(k==='u')post({undo:true})};
load();
</script>"""


def serve():
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    from PIL import Image
    order = [r["sheet"] for r in draw()["sheets"]]
    extra = {r["sheet"] for r in draw()["sheets"] if r.get("extra")}
    EXTRAS = [f"extra {i}" for i in range(1, 13)]
    names = {r["sheet"]: r["name"] for r in draw()["sheets"]}
    mg = margins()
    F = T / "points.json"
    P = json.loads(F.read_text()) if F.exists() else {"sheets": {}, "log": []}
    TW = 300
    imgs = {}

    def pic(sid):
        if sid not in imgs:
            imgs[sid] = Image.open(PICS / f"{sid}.jpg").convert("RGB")
        return imgs[sid]

    def state():
        for n, sid in enumerate(order):
            rec = P["sheets"].setdefault(sid, {"name": names[sid], "frame": {}, "skipped": []})
            allc = CORNERS + (EXTRAS if sid in extra and not rec.get("extras_done") else [])
            todo = [c for c in allc if c not in rec["frame"] and c not in rec["skipped"]]
            if not todo:
                continue
            c = todo[0]
            w, h = pic(sid).size
            if c.startswith("extra"):
                last = rec["frame"][P["log"][-1][1]] if P["log"] and P["log"][-1][0] == sid and P["log"][-1][1] in rec["frame"] else [w / 2, h / 2]
                return dict(id=sid, name=names[sid], corner=c, k=allc.index(c) + 1, of=f"4 + extras", aim=list(last), size=[w, h],
                            tw=TW, left=len(order) - n, extra=True)
            base = {"top left": (mg[0] * w, mg[1] * h), "top right": (mg[2] * w, mg[1] * h),
                    "bottom right": (mg[2] * w, mg[3] * h), "bottom left": (mg[0] * w, mg[3] * h)}
            off = np.mean([np.array(rec["frame"][k]) - base[k] for k in rec["frame"]], 0) if rec["frame"] else np.zeros(2)
            aim = np.array(base[c]) + off
            return dict(id=sid, name=names[sid], corner=c, k=CORNERS.index(c) + 1, of=4, aim=aim.tolist(), size=[w, h], tw=TW,
                        left=len(order) - n, extra=False)
        return dict(done=True)

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def send(self, body, ct):
            self.send_response(200); self.send_header("Content-Type", ct); self.send_header("Cache-Control", "no-store")
            self.end_headers(); self.wfile.write(body)

        def do_GET(self):
            u, _, qs = self.path.partition("?")
            q = dict(kv.split("=") for kv in qs.split("&")) if qs else {}
            if u == "/":
                self.send(PAGE.encode(), "text/html; charset=utf-8")
            elif u == "/state":
                self.send(json.dumps(state()).encode(), "application/json")
            elif u in ("/crop", "/thumb"):
                im = pic(q["id"])
                if u == "/crop":
                    x, y = int(q["x"]), int(q["y"])
                    out = Image.new("RGB", (VIEW, VIEW), (90, 90, 90))
                    out.paste(im.crop((x, y, x + VIEW, y + VIEW)), (0, 0))
                else:
                    out = im.copy(); out.thumbnail((TW, 10000))
                b = io.BytesIO(); out.save(b, "JPEG", quality=88)
                self.send(b.getvalue(), "image/jpeg")
            else:
                self.send_error(404)

        def do_POST(self):
            d = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            if d.get("undo"):
                if P["log"]:
                    sid, c = P["log"].pop()
                    rec = P["sheets"][sid]
                    if c == "__extras_done":
                        rec.pop("extras_done", None)
                    rec["frame"].pop(c, None)
                    if c in rec["skipped"]:
                        rec["skipped"].remove(c)
            elif d.get("extras_done"):
                P["sheets"][d["id"]]["extras_done"] = True
                P["log"].append([d["id"], "__extras_done"])
            else:
                rec = P["sheets"][d["id"]]
                if d["xy"] is None:
                    rec["skipped"].append(d["corner"])
                else:
                    rec["frame"][d["corner"]] = d["xy"]
                P["log"].append([d["id"], d["corner"]])
                rec["t"] = datetime.datetime.now().isoformat(timespec="seconds")
            F.write_text(json.dumps(P, indent=1, ensure_ascii=False))
            self.send(b"ok", "text/plain")

    print(f"http://127.0.0.1:{PORT}/")
    ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()


def score():
    import frame_finder_325 as v1
    import frame_finder2_325 as v2
    import frame_finder3_325 as v3
    P = json.loads((T / "points.json").read_text())["sheets"]
    W = ROOT / "place-61-325"
    C = json.loads((W / "points.json").read_text())["sheets"]
    train = [s for s, r in C.items() if len(r.get("frame", {})) == 4]
    v1.W = W.parent / "v3-test-325"          # pictures for the test sheets
    ex = {c: [] for c in CORNERS}
    for j in train:
        d = np.clip(np.median(np.asarray(__import__("PIL.Image").Image.open(W / "pictures" / f"{j}.jpg").convert("L"), float)) -
                    np.asarray(__import__("PIL.Image").Image.open(W / "pictures" / f"{j}.jpg").convert("L"), float), 0, None)
        for c in CORNERS:
            p = v2.patch(d, *C[j]["frame"][c], 30)
            if p is not None:
                ex[c].append(p)
    half = {r["id"]: r["sheet_half"] for r in live()["first"]}
    rows, errs, ok, answered, scored = [], [], 0, 0, 0
    for r in draw()["sheets"]:
        sid = r["sheet"]
        truth = P.get(sid, {}).get("frame", {})
        if len(truth) < 4:
            rows.append(dict(name=r["name"], result="not scored: fewer than 4 clicked corners"))
            continue
        scored += 1
        from PIL import Image
        im = np.asarray(Image.open(PICS / f"{sid}.jpg").convert("L"), float)
        d = np.clip(np.median(im) - im, 0, None)
        v1.HALF[sid] = half.get(sid)
        g = v1.find(PICS / f"{sid}.jpg", half.get(sid))
        f = None
        if g:
            f = {c: [float(v) for v in v2.refine(d, g[c], ex[c], 20, 30)[0]] for c in CORNERS}
            if not v3.shape_ok(f):
                f = None
        if f is None:
            rows.append(dict(name=r["name"], result="no answer", truth_standard=bool(v3.shape_ok(truth))))
            continue
        answered += 1
        e = [float(np.hypot(*(np.array(f[c]) - truth[c]))) for c in CORNERS]
        errs += e; ok += all(v <= 50 for v in e)
        rows.append(dict(name=r["name"], result="answered", err_px=[round(v, 1) for v in e]))
    res = dict(scored=scored, answered=answered, rows=rows)
    if answered:
        e = np.array(errs)
        res.update(median=float(np.median(e)), p90=float(np.percentile(e, 90)), max=float(e.max()), all4_50=ok)
        res["verdict"] = ("no verdict: fewer than 6 answered" if answered < 6 else
                          "pass" if (res["median"] <= 8 and res["p90"] <= 30 and ok >= 0.9 * answered and answered >= 0.5 * scored) else "fail")
    (T / "score.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    for x in rows:
        print(x)
    print({k: v for k, v in res.items() if k != "rows"})


if __name__ == "__main__":
    {"fetch": fetch, "serve": serve, "score": score}[sys.argv[1]]()
