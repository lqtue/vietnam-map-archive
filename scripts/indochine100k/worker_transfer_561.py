#!/usr/bin/env python3
"""The 1st-edition worker, frozen, on the 2nd edition (rule: docs/research/worker-transfer-561.md).
    VMA_TILES_R2=1 python3 worker_transfer_561.py windows      # 600 px corner windows (tile host only)
    <.venv-train python> worker_transfer_561.py corners       # corner finder v2, frozen
    VMA_TILES_R2=1 python3 worker_transfer_561.py crops        # corner-value crops at the worker's corners
    python3 worker_transfer_561.py ocr                         # OCR corner-km-v1 on Colab (vma_place.ocr)
    python3 worker_transfer_561.py score                       # T1, T2, T3, once"""
import json, math, os, random, socket, sys
from pathlib import Path
HERE = Path(__file__).resolve(); REPO = HERE.parents[2]
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(REPO / "work/core")); sys.path.insert(0, str(REPO / "work/placement"))
W = REPO / "work/indochine-100k"; O = W / "transfer-561"; SJ = Path.home() / "Work/Projects/vietnam-map-archive/work/indochine-100k"
BOX = {"NW": (-280, -180, 800, 260), "NE": (-520, -180, 800, 280), "SW": (-300, -100, 840, 300), "SE": (-540, -100, 840, 300)}
SEED = 20261213

def v4():
    g = socket.getaddrinfo
    def f(*a, **k):
        k["family"] = socket.AF_INET
        if len(a) > 2: a = a[:2] + a[3:]
        return g(*a, **k)
    socket.getaddrinfo = f

def trial(): return {s["sheet"]: s for s in json.loads((W / "grid-trial-561-hand.4f8a9adeaf0d.json").read_text())["sheets"]}
def faults():
    out = {}
    for r in json.loads((W / "grid-faults-561.json").read_text()):
        if r["from"] == "stored record" and not r["name"].startswith("Phu Diên Châu"): out[r["sheet"]] = r["cell"]
    return out

def windows():
    """Every window: (sheet, corner, centre, set). T1 centres = the click window centres; others = stored corner + seeded jitter."""
    out, t1 = [], set()
    for suf in ("", "-r2"):
        d = json.loads((W / f"corner-clicks-561{suf}-draw.json").read_text())
        a = json.loads((W / f"corner-clicks-561{suf}-answers.json").read_text())
        for w in d["windows"]:
            if w.get("repeat"): continue
            r = a[str(w["i"])]
            click = [w["x0"] + r["x"], w["y0"] + r["y"]] if r["status"] == "click" else None
            out.append(dict(sheet=w["sheet"], corner=w["corner"], centre=[w["x0"] + 240, w["y0"] + 240], click=click, set="T1"))
            t1.add(w["sheet"])
    rng = random.Random(SEED)
    blind = [r["sheet"] for r in json.loads((W / "blind-561/draw.json").read_text())["sheets"]]
    for s in sorted(set(blind) | set(faults())):
        if s in t1: continue
        d = json.loads((SJ / f"{s}.json").read_text())
        for c in ("NW", "NE", "SE", "SW"):
            x, y = d["corners"][c]
            out.append(dict(sheet=s, corner=c, centre=[round(x + rng.uniform(-140, 140)), round(y + rng.uniform(-140, 140))], click=None, set="T2T3"))
    return out

def fetch_windows():
    assert os.environ.get("VMA_TILES_R2") == "1"; v4()
    from vma_core import iiif as I
    (O / "win").mkdir(parents=True, exist_ok=True); n = 0
    for w in windows():
        p = O / "win" / f"{w['sheet']}_{w['corner']}.png"
        if p.exists(): continue
        base = f"https://iiif.maparchive.vn/iiif/{w['sheet']}"; info = I._cached_info(base)
        x0 = min(max(w["centre"][0] - 300, 0), info["width"] - 600); y0 = min(max(w["centre"][1] - 300, 0), info["height"] - 600)
        I.fetch_crop_level0(base, x0, y0, 600, 600, 600).convert("RGB").save(p); n += 1
        (O / "win" / f"{w['sheet']}_{w['corner']}.json").write_text(json.dumps([x0, y0]))
    (O / "windows.json").write_text(json.dumps(windows(), indent=1)); print("windows fetched", n)

def corners():
    """Frozen corner finder v2: flips and decline rule as corner_model_test_325.py (spread <= 3 px)."""
    import numpy as np, torch
    from PIL import Image
    sys.argv = [sys.argv[0], str(W / "corner-audit-325/model-v2/train-data")]   # corner_model_325 reads its labels at import
    import corner_model_325 as M
    model = M.UNet(); model.load_state_dict(torch.load(W / "corner-audit-325/model-v2/model.pt", map_location="cpu")); model.eval()
    def flip(a, c):
        if c in ("NE", "SE"): a = a[:, ::-1]
        if c in ("SW", "SE"): a = a[::-1, :]
        return np.ascontiguousarray(a)
    def fl(c, x, y):
        if c in ("NE", "SE"): x = 599 - x
        if c in ("SW", "SE"): y = 599 - y
        return x, y
    out = []
    for w in json.loads((O / "windows.json").read_text()):
        k = f"{w['sheet']}_{w['corner']}"; x0, y0 = json.loads((O / "win" / f"{k}.json").read_text()); c = w["corner"]
        img = flip(np.asarray(Image.open(O / "win" / f"{k}.png").convert("RGB")), c)
        cx, cy = fl(c, w["centre"][0] - x0, w["centre"][1] - y0)
        x, y, sp, ht = M.predict(model, img, centre=(cx, cy))
        ux, uy = fl(c, x, y)
        out.append(dict(w, found=[x0 + ux, y0 + uy], spread=sp, height=ht, answered=sp <= 3.0))
    (O / "corners.json").write_text(json.dumps(out, indent=1)); print("corners", len(out), "answered", sum(r["answered"] for r in out))

def rect_of(sid):
    """Catalogue cell frame (km, false-origin convention) per corner: misfiled sheets take their stored-record cell."""
    t = trial()[sid]; xl, xr, yb, yt = t["rect_km"]; f = faults().get(sid)
    if f: w, h = xr - xl, yt - yb; xl, yb = f; xr, yt = xl + w, yb + h
    return {"NW": (xl, yt), "NE": (xr, yt), "SE": (xr, yb), "SW": (xl, yb)}

def fit(src, dst):
    """least squares map src (n,2) -> dst (n,2): affine with 3+, similarity with 2."""
    import numpy as np
    src, dst = np.asarray(src, float), np.asarray(dst, float)
    if len(src) >= 3:
        M = np.linalg.lstsq(np.c_[src, np.ones(len(src))], dst, rcond=None)[0]; return lambda p: np.c_[np.atleast_2d(p), np.ones(len(np.atleast_2d(p)))] @ M
    a, b = src; A, B = dst; zs, zd = complex(*(b - a)), complex(*(B - A)); k = zd / zs
    def f(p):
        out = []
        for q in np.atleast_2d(p):
            z = complex(*(q - a)) * k; out.append([A[0] + z.real, A[1] + z.imag])
        return np.array(out)
    return f

def worker_corners():
    by = {}
    for r in json.loads((O / "corners.json").read_text()):
        if r["answered"]: by.setdefault(r["sheet"], {})[r["corner"]] = r["found"]
    return by

def crop_targets():
    out = {}
    for sid, ok in worker_corners().items():
        if len(ok) < 2: continue
        R = {c: (x, -y) for c, (x, y) in rect_of(sid).items()}       # km north is pixel down (as cell_325.targets)
        cs = sorted(ok); f = fit([R[c] for c in cs], [ok[c] for c in cs])
        out[sid] = {c: (ok[c] if c in ok else [float(v) for v in f([R[c]])[0]]) for c in ("NW", "NE", "SE", "SW")}
    return out

def fetch_crops():
    assert os.environ.get("VMA_TILES_R2") == "1"; v4()
    from vma_core import iiif as I
    (O / "crops").mkdir(parents=True, exist_ok=True); T = crop_targets(); n = 0; skipped = []
    for sid, cs in T.items():
        base = f"https://iiif.maparchive.vn/iiif/{sid}"; info = I._cached_info(base)
        for c, (x, y) in cs.items():
            p = O / "crops" / f"{sid}.{c}.jpg"
            if p.exists(): continue
            dx, dy, w, h = BOX[c]
            X0, Y0 = max(0, int(x + dx)), max(0, int(y + dy)); X1, Y1 = min(info["width"], int(x + dx + w)), min(info["height"], int(y + dy + h))
            if X1 - X0 < 100 or Y1 - Y0 < 50: skipped.append(f"{sid}.{c}"); continue      # predicted corner off the scan: not read
            I.fetch_crop_level0(base, X0, Y0, X1 - X0, Y1 - Y0, (X1 - X0) // 2).convert("RGB").save(p, quality=92); n += 1
    (O / "crop-targets.json").write_text(json.dumps(T, indent=1)); print("sheets read", len(T), "crops fetched", n, "skipped off-scan", skipped)

def run_ocr():
    from vma_place import ocr
    imgs = sorted((O / "crops").glob("*.jpg"))
    T = ocr.read(imgs, "corner-km-v1", "colab", session="vmaxfer")
    (O / "texts.json").write_text(json.dumps({Path(k).name: v for k, v in T.items()}, ensure_ascii=False, indent=0)); print("texts", len(T))

def checks(sid, ok):
    """Frame checks with the frozen 1st-edition cut-offs (route_325.checks, without the cell signals)."""
    import numpy as np
    C = json.loads((REPO / "work/placement/vma_place/profiles/indochine-100k-1st.json").read_text())["checks"]
    if len(ok) < C["S3_min_corners"]: return ["S3 fewer than 2 corners"]
    R = rect_of(sid); w_km = R["NE"][0] - R["NW"][0]; h_km = R["NW"][1] - R["SW"][1]; sig = []
    pts = {c: np.array(v, float) for c, v in ok.items()}
    def d(a, b): return float(np.hypot(*(pts[a] - pts[b])))
    ws = [d(a, b) for a, b in (("NW", "NE"), ("SW", "SE")) if a in pts and b in pts]
    hs = [d(a, b) for a, b in (("NW", "SW"), ("NE", "SE")) if a in pts and b in pts]
    if ws and hs:
        ratio = (np.mean(hs) / np.mean(ws)) / ((h_km / w_km) * C["S11b_pixel_aspect"])
        if abs(ratio - 1) * 100 > C["S11b_shape_vs_record_pct"]: sig.append("S11b shape vs record")
    if len(pts) == 4:
        pairs = [(d("NW", "NE"), d("SW", "SE")), (d("NW", "SW"), d("NE", "SE")), (d("NW", "SE"), d("NE", "SW"))]
        if max(abs(a - b) / ((a + b) / 2) for a, b in pairs) * 100 > C["S10_opposite_sides_pct"]: sig.append("S10 opposite sides")
    ppk = [x / w_km for x in ws] + [x / h_km for x in hs]
    if ppk and min(abs(np.mean(ppk) / m - 1) for m in C["S14_scan_px_per_km"]) * 100 > C["S14_px_per_km_vs_median_pct"]: sig.append("S14 scale vs edition")
    return sig

def score():
    import numpy as np
    from collections import Counter
    from scipy.stats import beta
    from pyproj import Transformer
    import km_reader11_325 as V, km_plant10_325 as P10
    res = {}
    # T1 corners
    rows = [r for r in json.loads((O / "corners.json").read_text()) if r["set"] == "T1" and r["click"]]
    ans = [r for r in rows if r["answered"]]
    err = [math.hypot(r["found"][0] - r["click"][0], r["found"][1] - r["click"][1]) for r in ans]
    over = sum(e > 12 for e in err)
    t1 = dict(corners=len(rows), answered=len(ans), coverage=len(ans) / len(rows), over12=over,
              over12_bound=float(beta.ppf(0.95, over + 1, len(ans) - over)) if ans else None,
              median_px=float(np.median(err)) if err else None, p90_px=float(np.percentile(err, 90)) if err else None, max_px=max(err) if err else None)
    t1["verdict"] = "pass" if t1["coverage"] >= 0.8 and over / max(1, len(ans)) <= 0.02 and (t1["median_px"] or 99) <= 4 else "FAIL"
    res["T1"] = t1
    # T2 cells
    texts = json.loads((O / "texts.json").read_text()); tr = trial(); F = faults(); WC = worker_corners()
    targets = json.loads((O / "crop-targets.json").read_text())
    cs = {sid: {c: (texts[f"{sid}.{c}.jpg"], list(rect_of(sid)[c])) for c in ("NW", "NE", "SE", "SW") if f"{sid}.{c}.jpg" in texts} for sid in targets}
    name = {sid: tr[sid]["name"] for sid in tr}
    by = {}
    for sid in cs: by.setdefault(V.base(name[sid]), {})[V.half(name[sid])] = sid
    def sib(sid):
        o = {"W": "E", "E": "W"}.get(V.half(name[sid])); return by.get(V.base(name[sid]), {}).get(o) if o else None
    verd = {sid: (V.sheet(cs[sid], cs.get(sib(sid))) if cs[sid] else "decline") for sid in cs}
    mis_fixed = [name[s] for s in F if verd.get(s) == "fixed"]
    plants = []
    for sid, c4 in cs.items():
        if sid in F or not c4: continue
        sb = sib(sid); S2 = cs.get(sb)
        for sh in P10.SHIFTS:
            if V.sheet({c: (t, P10.shifted(e, sh)) for c, (t, e) in c4.items()}, S2) == "fixed": plants.append((name[sid], str(sh)))
        if S2 and sb not in F:
            sx = next(iter(S2.values()))[1][0] - next(iter(c4.values()))[1][0]
            if V.sheet({c: (t, P10.shifted(e, (0, sx / 37.5))) for c, (t, e) in c4.items()}, S2) == "fixed": plants.append((name[sid], "swap"))
    blind = [r["sheet"] for r in json.loads((W / "blind-561/draw.json").read_text())["sheets"]]
    allsheets = sorted(set(blind) | set(F) | {r["sheet"] for r in json.loads((O / "windows.json").read_text())})
    t2 = dict(sheets=len(allsheets), read=len(cs), verdicts=dict(Counter(verd.get(s, "not read (corners)") for s in allsheets)),
              misfiled=len(F), misfiled_fixed_at_catalogue=mis_fixed, misfiled_verdicts={name[s]: verd.get(s, "not read") for s in F},
              plants_tried=sum(len(P10.SHIFTS) for s in cs if s not in F and cs[s]), plants_accepted=plants)
    t2["verdict"] = "pass" if not mis_fixed and not plants else "FAIL"
    res["T2"] = t2
    # T3 ground
    import blind_561 as B
    P = B.load_points() if hasattr(B, "load_points") else json.loads((W / "blind-561/points.json").read_text())
    T = Transformer.from_crs("+proj=bonne +lat_1=17.1 +lon_0=105.8372291667 +ellps=clrk80ign +units=m +no_defs", "EPSG:4326", always_xy=True)
    shift = np.array(json.loads((W / "grid-trial-561-hand.4f8a9adeaf0d.json").read_text())["shift_m"])
    rows3, routed = [], {}
    for sid in blind:
        v = P["sheets"].get(sid)
        if not v or len(v["pairs"]) < 2: continue
        ok = WC.get(sid, {}); sig = checks(sid, ok)
        if verd.get(sid) != "fixed": sig.append(f"S15 cell {verd.get(sid, 'not read')}")
        if sig: routed[name[sid]] = sig; continue
        R = rect_of(sid); c = sorted(ok)
        src = [ok[k] for k in c]; dst = [((R[k][0] - 700) * 1000 + shift[0], (R[k][1] - 1000) * 1000 + shift[1]) for k in c]
        if len(c) == 2: dst = [(x, -y) for x, y in dst]
        f = fit(src, dst)
        px = np.array([q["pixel"] for q in v["pairs"]], float); g = f(px)
        if len(c) == 2: g[:, 1] = -g[:, 1]
        lon, lat = T.transform(g[:, 0], g[:, 1]); ll = np.c_[lon, lat]
        la, lo = np.array([q["modern"] for q in v["pairs"]], float).T
        e_w = B.metres(ll, la, lo); e_l, _ = B.misses(sid, v["pairs"], {})
        rows3.append(dict(name=name[sid], n=len(px), worker=float(np.median(e_w)), live=float(np.median(e_l)), corners=len(ok)))
    harmed = [r["name"] for r in rows3 if r["worker"] - r["live"] > 50 or r["worker"] > 5000]
    wrong = [r["name"] for r in rows3 if r["worker"] > 5000]
    d = float(np.median([r["worker"] for r in rows3]) - np.median([r["live"] for r in rows3])) if rows3 else None
    t3 = dict(scorable=sum(1 for s in blind if P["sheets"].get(s) and len(P["sheets"][s]["pairs"]) >= 2), placed_scored=len(rows3), routed=routed,
              harmed=harmed, wrong_cell=wrong, median_worker=float(np.median([r["worker"] for r in rows3])) if rows3 else None,
              median_live=float(np.median([r["live"] for r in rows3])) if rows3 else None, median_diff=d,
              paired_median=float(np.median([r["worker"] - r["live"] for r in rows3])) if rows3 else None, rows=rows3)
    t3["verdict"] = "KILL" if len(harmed) >= 4 or wrong else ("pass" if len(harmed) <= 1 and d is not None and d <= 30 else "FAIL")
    res["T3"] = t3
    res["overall"] = "transfers" if all(res[k]["verdict"] == "pass" for k in ("T1", "T2", "T3")) else "does not transfer"
    (O / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=str))
    print(json.dumps({k: ({kk: vv for kk, vv in v.items() if kk not in ("rows", "routed")} if isinstance(v, dict) else v) for k, v in res.items()}, indent=1, ensure_ascii=False, default=str))

if __name__ == "__main__":
    {"windows": fetch_windows, "corners": corners, "crops": fetch_crops, "ocr": run_ocr, "score": score}[sys.argv[1]]()
