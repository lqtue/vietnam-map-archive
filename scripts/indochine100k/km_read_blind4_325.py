#!/usr/bin/env python3
"""Fresh blind test of the corner-km reader v3, 1st edition. Rule: docs/research/km-reader-local-325.md (section
'Fresh blind test of v2'). Local only; crops are third-party images and stay out of the repository.

    python3 km_read_blind2_325.py check            # expected-km derivation checked on development sheets
    python3 km_read_blind2_325.py draw             # sample 40 of the unused sheets (once)
    VMA_TILES_R2=1 python3 km_read_blind2_325.py fetch   # both top-corner crops, tiles host only
    python3 km_read_blind2_325.py serve [port]     # typing page, default 8816
    python3 km_read_blind2_325.py score            # once, after the sitting (needs the OCR environment)"""
import hashlib, json, os, random, sys, tempfile, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve(); sys.path.insert(0, str(HERE.parent))
ROOT = HERE.parents[2] / "work/indochine-100k"
OUT = ROOT / "km-read-blind4-325"
SEED, N = 20261215, 27
def _bonne():
    from pyproj import Transformer
    return Transformer.from_crs("+proj=longlat +ellps=clrk80ign +no_defs",
                             "+proj=bonne +lat_1=17.1 +lon_0=105.8372291667 +ellps=clrk80ign +units=m +no_defs", always_xy=True)
BOX = {"top_left": (-280, -180, 800, 260), "top_right": (-520, -180, 800, 280)}   # full px: dx, dy, w, h (= printkm_325 x2)
FALSE_ORIGIN = {"Borikhane (W)", "Borikhane (E)", "Battambang (E)"}

def live():
    return json.loads((ROOT / "first-325/live-after-write-2026-12-07.json").read_text())

def corners(a):
    feats = a["items"][0]["body"]["features"]
    pts = [(f["properties"]["resourceCoords"], f["geometry"]["coordinates"]) for f in feats]
    tl = min(pts, key=lambda p: p[0][0] + p[0][1]); tr = max(pts, key=lambda p: p[0][0] - p[0][1])   # 5 x 5 control grid
    return {"top_left": tl, "top_right": tr}

def expect(name, lonlat):
    x, y = _bonne().transform(*lonlat); x /= 1000; y /= 1000
    x = round(x / 37.5) * 37.5; y = round(y / 50) * 50          # nearest printed corner (absorbs the shift)
    if " ".join(name.split()) in FALSE_ORIGIN: return [x + 700, y + 1000]
    return [abs(x), abs(y)]

def unused():
    import km_reader_325 as K
    d, T = K.crops(); used = {c["id"] for c in d} | {t["id"] for t in T}
    used |= {k["id"] for k in json.loads((ROOT / "km-read-blind2-325/key.json").read_text())}
    used |= {k["id"] for k in json.loads((ROOT / "km-read-blind3-325/key.json").read_text())}
    L = live(); names = {s["id"]: s["name"] for s in L["first"]}
    return sorted(i for i in L["ann"] if i not in used), names

def check():
    import km_reader_325 as K
    d, _ = K.crops(); L = live(); names = {s["id"]: s["name"] for s in L["first"]}; bad = 0; n = 0
    for c in d:
        if c["id"] not in L["ann"]: continue
        e = expect(names[c["id"]], corners(L["ann"][c["id"]])[c["corner"]][1]); n += 1
        if e != [abs(v) for v in c["expect"]]: bad += 1; print("differs", names[c["id"]], c["corner"], e, c["expect"])
    print(n, "development corners checked;", bad, "differ")

def draw():
    if (OUT / "draw.json").exists(): sys.exit("draw.json exists: the draw is made once")
    ids, names = unused(); L = live()
    sample = random.Random(SEED).sample(ids, N)
    # consistency plants: 4 crops Tuệ already typed in the first blind test (values known), not marked on the page
    old = json.loads((ROOT / "km-read-blind3-325/key.json").read_text()); ans = {a["i"]: a for a in json.loads((ROOT / "km-read-blind3-325/answers.json").read_text())}
    plants = random.Random(SEED + 1).sample([k for k in old if k["kind"] == "sample" and ans[k["i"]].get("vals")], 4)
    items = []
    for sid in sample:
        for c, (px, ll) in corners(L["ann"][sid]).items():
            items.append(dict(kind="sample", id=sid, name=names[sid], corner=c, px=px, expect=expect(names[sid], ll)))
    for k in plants:
        items.append(dict(kind="repeat", id=k["id"], name=k["name"], corner=k["corner"], src=k["file"], typed_before=ans[k["i"]]["vals"]))
    random.Random(SEED + 2).shuffle(items)
    for n, it in enumerate(items): it["i"] = n; it["file"] = f"c{n:02d}.jpg"
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "key.json").write_text(json.dumps(items, indent=1, ensure_ascii=False))
    (OUT / "draw.json").write_text(json.dumps(dict(seed=SEED, population=len(ids), sample=sample, order=[(it["id"], it["corner"]) for it in items]), indent=1))
    (OUT / "answers.json").write_text(json.dumps([dict(i=it["i"]) for it in items], indent=1))
    print("population", len(ids), "| sample", len(sample), "| crops", len(items))
    for f in ("draw.json", "key.json"): print("sha256", f, hashlib.sha256((OUT / f).read_bytes()).hexdigest())

def fetch():
    assert os.environ.get("VMA_TILES_R2") == "1", "set VMA_TILES_R2=1"
    import requests, shutil
    from PIL import Image
    sys.path.insert(0, str(HERE.parents[2] / "work/core"))
    from vma_core import iiif as I
    real, count = requests.get, [0]
    def only(url, *a, **k):
        assert url.startswith("https://tiles.maparchive.vn/"), f"refused: {url}"; count[0] += 1; return real(url, *a, **k)
    requests.get = only
    get = I._vma_get
    def only_s(url, *a, **k):
        assert url.startswith("https://tiles.maparchive.vn/"), f"refused: {url}"; count[0] += 1; return get(url, *a, **k)
    I._vma_get = only_s
    base = {s["id"]: s["iiif_image"] for s in live()["first"]}
    (OUT / "crops").mkdir(parents=True, exist_ok=True); size = {}
    for it in json.loads((OUT / "key.json").read_text()):
        out = OUT / "crops" / it["file"]
        if out.exists(): continue
        if it["kind"] == "repeat":
            Image.open(ROOT / "km-read-blind3-325/crops" / it["src"]).save(out, quality=92); continue
        sid = it["id"]
        if sid not in size: info = I.get_image_info(base[sid]); size[sid] = (info["width"], info["height"])
        W, H = size[sid]; x, y = it["px"]; dx, dy, w, h = BOX[it["corner"]]
        X0, Y0 = max(0, x + dx), max(0, y + dy); X1, Y1 = min(W, x + dx + w), min(H, y + dy + h)
        im = I.fetch_crop_level0(base[sid], X0, Y0, X1 - X0, Y1 - Y0, (X1 - X0) // 2)
        im.convert("RGB").save(out, quality=92)
        print(it["i"], "| requests so far:", count[0], flush=True)
    print("tile requests", count[0])

PAGE = r"""<!doctype html><html><head><meta charset="utf-8"><title>Corner km</title>
<style>body{font:16px system-ui;background:#f4f1ea;margin:20px}img{width:960px;image-rendering:auto;border:1px solid #999;display:block}
#t{font-size:22px;width:260px;margin-top:12px}.h{color:#555;font-size:14px;margin:8px 0}</style></head><body>
<div class=h>Type the two printed km values: the one written across first, then the one written up the side ("75 50").
Enter = save and next. <b>n</b> = no km label in this crop. <b>u</b> = can't read. Arrows = move. Type what is printed, not what you expect.</div>
<div id=c></div><img id=im><input id=t autocomplete=off><div class=h id=s></div>
<script>let q=[],i=0;
fetch('/items').then(r=>r.json()).then(d=>{q=d;i=Math.max(0,q.findIndex(x=>!x.done));if(i<0)i=0;show()});
function show(){const it=q[i];document.getElementById('im').src='/crop/'+it.file;const t=document.getElementById('t');t.value=it.text||'';t.focus();
document.getElementById('s').textContent=(i+1)+' of '+q.length+' | answered '+q.filter(x=>x.done).length;t0=Date.now()}
function save(text,status){const it=q[i];fetch('/answer',{method:'POST',body:JSON.stringify({i:it.i,text:text,status:status,secs:(Date.now()-t0)/1000})});
it.done=true;it.text=text;if(i<q.length-1)i++;show()}
document.getElementById('t').addEventListener('keydown',e=>{const v=e.target.value.trim();
if(e.key==='Enter'&&v){if(v==='n')save('', 'no label');else if(v==='u')save('','unreadable');else save(v,'typed')}
if(e.key==='ArrowRight'){i=Math.min(q.length-1,i+1);show()} if(e.key==='ArrowLeft'){i=Math.max(0,i-1);show()}});
</script></body></html>"""

def serve():
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 8816
    key = json.loads((OUT / "key.json").read_text()); AF = OUT / "answers.json"
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def _send(self, body, ct):
            self.send_response(200); self.send_header("Content-Type", ct); self.end_headers(); self.wfile.write(body)
        def do_GET(self):
            if self.path == "/": return self._send(PAGE.encode(), "text/html; charset=utf-8")
            if self.path == "/items":
                ans = {a["i"]: a for a in json.loads(AF.read_text())}
                return self._send(json.dumps([dict(i=k["i"], file=k["file"], done="status" in ans[k["i"]], text=ans[k["i"]].get("text", "")) for k in key]).encode(), "application/json")
            if self.path.startswith("/crop/"):
                p = OUT / "crops" / Path(self.path).name
                return self._send(p.read_bytes(), "image/jpeg")
            self.send_error(404)
        def do_POST(self):
            d = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            ans = json.loads(AF.read_text())
            vals = [float(v.replace(",", ".")) for v in d["text"].split()] if d["status"] == "typed" else None
            ans[d["i"]] = dict(i=d["i"], status=d["status"], text=d["text"], vals=vals, secs=round(d["secs"], 1), at=time.strftime("%Y-%m-%dT%H:%M:%S"))
            fd, tmp = tempfile.mkstemp(dir=OUT); os.write(fd, json.dumps(ans, indent=1).encode()); os.close(fd); os.replace(tmp, AF)
            self._send(b"ok", "text/plain")
    print(f"http://localhost:{port}"); ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()

if __name__ == "__main__":
    if sys.argv[1] != "score": {"check": check, "draw": draw, "fetch": fetch, "serve": serve}[sys.argv[1]]()

def score():
    """Once, after the sitting. v2 frozen at d9a46b49 (km_reader2_325.decide); OCR settings as frozen (server, x3, contrast)."""
    import numpy as np, random as R
    from collections import defaultdict
    from PIL import Image, ImageOps, ImageFilter
    from paddleocr import PaddleOCR
    from scipy.stats import beta
    import km_reader3_325 as V2
    key = json.loads((OUT / "key.json").read_text()); ans = {a["i"]: a for a in json.loads((OUT / "answers.json").read_text())}
    cache = OUT / "ocr.json"      # GPU texts, put here by the Colab job before scoring
    texts = json.loads(cache.read_text()) if cache.exists() else {}
    missing = [k["file"] for k in key if k["kind"] == "sample" and k["file"] not in texts]
    assert not missing, f"GPU texts missing for {len(missing)} crops: run the Colab job first"
    ocr = None and PaddleOCR(text_detection_model_name="PP-OCRv5_server_det", text_recognition_model_name="PP-OCRv5_server_rec",
                    use_doc_orientation_classify=False, use_doc_unwarping=False, use_textline_orientation=False)
    for k in key:
        if k["kind"] != "sample" or k["file"] in texts: continue
        im = Image.open(OUT / "crops" / k["file"]).convert("RGB"); im = im.resize((im.width * 3, im.height * 3), Image.LANCZOS)
        im = ImageOps.autocontrast(im.convert("L")).filter(ImageFilter.SHARPEN).convert("RGB")
        T = []
        for rot in (0, 90, 270): T += [str(t) for t in ocr.predict(np.asarray(im.rotate(rot, expand=True)))[0]["rec_texts"]]
        texts[k["file"]] = T; cache.write_text(json.dumps(texts, ensure_ascii=False))
    sheets = defaultdict(list); rows = []
    for k in key:
        a = ans.get(k["i"], {})
        if k["kind"] == "repeat":
            rows.append(dict(kind="repeat", name=k["name"], before=k["typed_before"], now=a.get("vals"), status=a.get("status"))); continue
        v, res = V2.decide(texts[k["file"]], k["expect"])
        typed = a.get("vals") if a.get("status") == "typed" else None
        ok = lambda vals: all(r is None or r == abs(x) for r, x in zip(res, vals))
        wrong = bool(typed) and len(typed) == 2 and not (ok(typed) or ok(typed[::-1]))
        contra = bool(typed) and len(typed) == 2 and sorted(map(abs, typed)) != sorted(map(abs, k["expect"]))
        r = dict(kind="sample", file=k["file"], name=k["name"], corner=k["corner"], expect=k["expect"], typed=typed, status=a.get("status"),
                 verdict=v, read=res, wrong=wrong, typed_contradicts_cell=contra)
        rows.append(r); sheets[k["id"]].append(r)
    rng = R.Random(20261213); S = []
    for sid, rs in sheets.items():
        fixed = V2.sheet([(r["verdict"], texts[r["file"]]) for r in rs]) == "fixed"
        readable = any(r["typed"] for r in rs)
        wrong = any(r["wrong"] for r in rs) or (fixed and any(r["typed_contradicts_cell"] for r in rs if r["typed"]))
        ks = [k for k in key if k["id"] == sid]; ax = rng.randrange(2); step = (37.5, 50.0)[ax]; sg = rng.choice((-1, 1))
        pv = []
        for k in ks:
            e = list(k["expect"]); e[ax] += sg * step; pv.append(V2.decide(texts[k["file"]], e)[0])
        planted_fixed = V2.sheet(list(zip(pv, [texts[k["file"]] for k in ks]))) == "fixed"
        S.append(dict(id=sid, name=rs[0]["name"], fixed=fixed, readable=readable, wrong=wrong, planted_fixed=planted_fixed))
    n_fixed = sum(s["fixed"] for s in S); n_read = sum(s["readable"] for s in S); n_wrong = sum(s["wrong"] for s in S)
    summ = dict(sheets=len(S), readable_sheets=n_read, fixed=n_fixed, fixed_on_readable=sum(s["fixed"] and s["readable"] for s in S),
                coverage=round(sum(s["fixed"] and s["readable"] for s in S) / max(1, n_read), 3), wrong=n_wrong,
                wrong_upper95=round(float(beta.ppf(.95, n_wrong + 1, max(1, n_fixed) - n_wrong)), 3) if n_fixed else None,
                planted_fixed=sum(s["planted_fixed"] for s in S),
                crop_wrong_accepts=sum(r["wrong"] for r in rows if r["kind"] == "sample"),
                repeats=[(r["name"], r["before"], r["now"]) for r in rows if r["kind"] == "repeat"],
                median_secs=float(np.median([a["secs"] for a in ans.values() if "secs" in a])))
    summ["verdict_wrong"] = "pass" if n_wrong == 0 and summ["planted_fixed"] == 0 else "FAIL"
    summ["verdict_coverage"] = "pass" if summ["coverage"] >= .7 else "FAIL"
    (OUT / "score.json").write_text(json.dumps(dict(summary=summ, sheets=S, rows=rows), indent=1, ensure_ascii=False))
    print(json.dumps(summ, indent=1, ensure_ascii=False))

if __name__ == "__main__" and sys.argv[1] == "score":
    score()
