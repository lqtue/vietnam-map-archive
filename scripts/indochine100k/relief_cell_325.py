"""Relief cell check, 1st edition (rule: docs/research/relief-cell-325.md, committed before any fit).
  PYTHONPATH=work/placement python3 scripts/indochine100k/relief_cell_325.py fit     -> work/indochine-100k/relief-cell-325.json
  PYTHONPATH=work/placement python3 scripts/indochine100k/relief_cell_325.py score   -> the cross-validated verdict
Run from the vma-indochine root."""
import json, sys
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts/indochine100k")); sys.path.insert(0, str(REPO / "work/placement"))
import terrain_pool_561 as TP
TP.DEM_DIR = Path.home() / "Work/Projects/vietnam-map-archive/work/indochine-100k/dem-glo30"
from vma_place import route_325 as RT
W = REPO / "work/indochine-100k"; SC = W / "relief-325"; OUT = W / "relief-cell-325.json"
ROUTING = REPO / "work/placement/runs/indochine-100k/2026-12-12-stage-1st/routing.json"
STEP = (37500.0, 50000.0); SHIFT = np.array(RT.P["shift_m"], float)
SEARCH_M, ERODE, SIG_D, SIG_F, SIG_C = 2000.0, 3, 1.0, 1.5, 4.5
CANDS = [(i, j) for j in (1, 0, -1) for i in (-1, 0, 1)]          # (across, up) cell steps; (0, 0) = own

def fit_sheet(sid, s):
    from PIL import Image
    from matplotlib.path import Path as MP
    f, ok = RT.place(s)
    if f is None: return None
    meta = json.loads((SC / f"{sid}.json").read_text()); F = meta["f"]
    rgb = np.array(Image.open(SC / f"{sid}.png")).astype(float); H, Wd = rgb.shape[:2]
    quad = np.array([s["audit"][c]["new"] if c in ok else s["audit"].get(c, {}).get("live") for c in ("NW", "NE", "SE", "SW")], dtype=object)
    if any(q is None for q in quad): quad = np.array(s["px"], float)[:, :2]
    q = np.array([list(map(float, x)) for x in quad]) / F
    yy, xx = np.mgrid[0:H, 0:Wd]
    inside = MP(q).contains_points(np.c_[xx.ravel(), yy.ravel()]).reshape(H, Wd)
    inside = ndi.binary_erosion(inside, iterations=ERODE)
    rb = rgb[..., 0] - rgb[..., 2]; dd = rb - ndi.median_filter(rb, size=7)
    A = ndi.gaussian_filter(np.clip(dd, 0, None), SIG_D) - ndi.gaussian_filter(np.clip(-dd, 0, None), SIG_D)
    A[~inside] = 0
    g = f(np.array([[0, 0], [F, 0], [0, F]], float)); mpp = float(np.hypot(*(g[1] - g[0])))
    pad = int(SEARCH_M / mpp) + 2
    ys, xs = np.mgrid[-pad:H + pad, -pad:Wd + pad]
    base = f(np.c_[(xs.ravel() + .5) * F, (ys.ravel() + .5) * F]) + SHIFT
    res = {}
    for i, j in CANDS:
        gx = base[:, 0] + i * STEP[0]; gy = base[:, 1] + j * STEP[1]
        lon, lat = RT.INV.transform(gx, gy)
        z = TP.dem_sample(np.asarray(lon).reshape(xs.shape), np.asarray(lat).reshape(xs.shape))
        nan = np.isnan(z); zin = z[pad:-pad, pad:-pad][inside[:, :]] if True else None
        cover = float(1 - nan[pad:-pad, pad:-pad][inside].mean())
        zz = zin[~np.isnan(zin)]
        relief = float(np.percentile(zz, 95) - np.percentile(zz, 5)) if zz.size > 50 else 0.0
        zf = np.where(nan, np.nanmean(z) if (~nan).any() else 0.0, z)
        B = ndi.gaussian_filter(zf, SIG_F) - ndi.gaussian_filter(zf, SIG_C)
        score = float(TP.ncc_surface(A, B, pad).max()) if cover > 0.05 else None
        res[f"{i},{j}"] = dict(score=None if score is None else round(score, 4), cover=round(cover, 3), relief_m=round(relief))
    return dict(sheet=sid, name=s["name"], m_per_px=round(mpp, 1), corners=len(ok), cands=res)

def fit():
    S = RT.sheets(); done = json.loads(OUT.read_text()) if OUT.exists() else {}
    for sid, s in S.items():
        if s["name"] in done or not (SC / f"{sid}.png").exists(): continue
        r = fit_sheet(sid, s)
        if r: done[s["name"]] = r; print(s["name"], {k: v["score"] for k, v in r["cands"].items()}, flush=True)
        OUT.write_text(json.dumps(done, indent=1, ensure_ascii=False))

def fair(c, own=False):
    return c["score"] is not None and c["cover"] >= 0.5 and c["relief_m"] >= (100 if own else 50)

def margins(r):
    """None if the sheet declines; else (own margin, [planted margins])."""
    C = r["cands"]
    if not fair(C["0,0"], own=True): return None
    nb = [k for k in C if k != "0,0" and fair(C[k])]
    if len(nb) < 5: return None
    own = C["0,0"]["score"] - max(C[k]["score"] for k in nb)
    planted = []
    for k in nb:
        others = [C[x]["score"] for x in ["0,0"] + nb if x != k]
        planted.append(C[k]["score"] - max(others))
    return own, planted

def score():
    D = json.loads(OUT.read_text()); R = json.loads(ROUTING.read_text())
    dev = sorted(n for n in D if n in R["placed"])
    m = {n: margins(D[n]) for n in dev}; use = [n for n in dev if m[n] is not None]
    ids = sorted(use, key=lambda n: D[n]["sheet"]); fold = {n: k % 5 for k, n in enumerate(ids)}
    wrong = planted_n = conf = 0; cuts = []
    for k in range(5):
        tr = [n for n in use if fold[n] != k]; te = [n for n in use if fold[n] == k]
        cut = max(p for n in tr for p in m[n][1]); cuts.append(round(cut, 4))
        wrong += sum(p > cut for n in te for p in m[n][1]); planted_n += sum(len(m[n][1]) for n in te)
        conf += sum(m[n][0] > cut for n in te)
    final = max(p for n in use for p in m[n][1])
    share = conf / max(1, len(use))
    verdict = "pass" if wrong == 0 and share >= .5 else ("KILL" if wrong > .005 * planted_n or share < .3 else "FAIL")
    tgt = {n: v for n, v in R["to_person"].items() if v == ["S15 cell not read"]}
    app = {}
    for n in tgt:
        if n not in D: app[n] = "no fit"; continue
        mm = margins(D[n]); app[n] = "declines" if mm is None else ("confirmed" if mm[0] > final else "not confirmed")
    info = {}
    for n, v in R["to_person"].items():
        if n in D and any("contradicts" in x or "odd frame" in x for x in v) or (n in D and n not in tgt and "S15 cell not read" in v):
            C = D[n]["cands"]; fk = [k for k in C if fair(C[k], own=(k == "0,0"))]
            info[n] = max(fk, key=lambda k: C[k]["score"]) if fk else "declines"
    res = dict(dev_sheets=len(dev), dev_declined=len(dev) - len(use), planted=planted_n, heldout_wrong_accepts=wrong,
               heldout_confirmed=conf, confirmed_share=round(share, 3), fold_cuts=cuts, final_cut=round(final, 4), verdict=verdict,
               apply=dict(sheets=len(tgt), confirmed=sorted(n for n, v in app.items() if v == "confirmed"),
                          counts={k: sum(v == k for v in app.values()) for k in set(app.values())}),
               info_preferred_cell=info)
    (W / "relief-cell-325-score.json").write_text(json.dumps(res, indent=1, ensure_ascii=False)); print(json.dumps(res, indent=1, ensure_ascii=False))

if __name__ == "__main__":
    {"fit": fit, "score": score}[sys.argv[1]]()
