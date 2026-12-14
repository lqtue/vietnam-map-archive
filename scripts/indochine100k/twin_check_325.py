"""Twin check: 1st-edition sheet vs the mosaic of placed 2nd-edition sheets (rule: docs/research/twin-check-325.md).
  PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/indochine100k/twin_check_325.py fit
  ... score
Run from the vma-indochine root."""
import json, sys, hashlib
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from PIL import Image
from matplotlib.path import Path as MP
REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "work/placement"))
from vma_place import route_325 as RT
W = REPO / "work/indochine-100k"; SC1 = W / "relief-325"; SC2 = W / "twin-561"; OUT = W / "twin-check-325.json"
ROUTING = REPO / "work/placement/runs/indochine-100k/2026-12-13-stage-1st-v10b/routing.json"
STEP = (37500.0, 50000.0); SEARCH = 4; ERODE = 3
CANDS = [(i, j) for j in (1, 0, -1) for i in (-1, 0, 1)]
MISFILED = {"Kralanh (W)", "Kralanh (E)", "Banteai Srei (W)", "Banteai Srei (E)", "Khong (W)", "Ya Li (E)", "Ban Khana (W)"}

def feats(rgb):
    rgb = rgb.astype(float) / 255
    dark = 1 - rgb.mean(2); blue = rgb[..., 2] - (rgb[..., 0] + rgb[..., 1]) / 2
    bp = lambda a: ndi.gaussian_filter(a, 1) - ndi.gaussian_filter(a, 4)
    return np.stack([bp(dark), bp(blue)])

def affine(src, dst):
    X = np.c_[np.asarray(src, float), np.ones(len(src))]; return np.linalg.lstsq(X, np.asarray(dst, float), rcond=None)[0]

ROUTING_2ND = W / "corpus-indochine-100k-2nd-routing.json"   # written by the corpus runner after the 2nd edition (CORPUS.md)

def mosaic():
    """Refit v2: the 2nd-edition sheets placed automatically in the same corpus run, by sheet id, on that run's trial frames."""
    placed = {v["sheet"] for v in json.loads(ROUTING_2ND.read_text())["placed"].values()}
    trial = json.loads((W / "grid-trial-561-v2.json").read_text())["sheets"]
    M = []
    for s in trial:
        sid = s["sheet"]
        if sid not in placed: continue
        if not (SC2 / f"{sid}.png").exists(): continue
        f2 = json.loads((SC2 / f"{sid}.json").read_text())["f"]
        x0, x1, y0, y1 = [(v - o) * 1000 for v, o in zip(s["frame_km"], (700, 700, 1000, 1000))]
        rect = {"NW": (x0, y1), "NE": (x1, y1), "SE": (x1, y0), "SW": (x0, y0)}
        cs = [c for c in ("NW", "NE", "SE", "SW") if c in s["corners"]]
        A = affine([rect[c] for c in cs], [s["corners"][c] for c in cs])      # ground m -> full-res pixel
        M.append(dict(name=s["name"], box=(x0, x1, y0, y1), A=A, f=f2,
                      F=feats(np.array(Image.open(SC2 / f"{sid}.png").convert("RGB")))))
    return M

def sample(M, gx, gy):
    out = np.full((2,) + gx.shape, np.nan)
    for m in M:
        x0, x1, y0, y1 = m["box"]
        k = (gx >= x0) & (gx < x1) & (gy >= y0) & (gy < y1)
        if not k.any(): continue
        p = np.c_[gx[k], gy[k], np.ones(k.sum())] @ m["A"] / m["f"]
        for b in (0, 1):
            out[b][k] = ndi.map_coordinates(m["F"][b], [p[:, 1], p[:, 0]], order=1, cval=np.nan)
    return out

def ncc(a, b):
    a = a - a.mean(); b = b - b.mean(); d = np.sqrt((a * a).sum() * (b * b).sum()); return float((a * b).sum() / d) if d else 0.0

def fit_sheet(sid, s, M):
    f, ok = RT.place(s)
    if f is None: return None
    meta = json.loads((SC1 / f"{sid}.json").read_text()); F1 = meta["f"]
    rgb = np.array(Image.open(SC1 / f"{sid}.png").convert("RGB")); H, Wd = rgb.shape[:2]
    A1 = feats(rgb)
    quad = [s["audit"][c]["new"] if c in ok else s["audit"].get(c, {}).get("live") for c in ("NW", "NE", "SE", "SW")]
    if any(q is None for q in quad): return None
    q = np.array(quad, float) / F1
    yy, xx = np.mgrid[0:H, 0:Wd]
    inside = ndi.binary_erosion(MP(q).contains_points(np.c_[xx.ravel(), yy.ravel()]).reshape(H, Wd), iterations=ERODE)
    P = SEARCH; ys, xs = np.mgrid[-P:H + P, -P:Wd + P]
    base = f(np.c_[(xs.ravel() + .5) * F1, (ys.ravel() + .5) * F1])
    res = {}
    for i, j in CANDS:
        gx = (base[:, 0] + i * STEP[0]).reshape(xs.shape); gy = (base[:, 1] + j * STEP[1]).reshape(xs.shape)
        B = sample(M, gx, gy)
        Bc = B[:, P:P + H, P:P + Wd]
        cover = float((~np.isnan(Bc[0][inside])).mean())
        best = None
        if cover >= 0.5:
            for dy in range(-P, P + 1):
                for dx in range(-P, P + 1):
                    Bs = B[:, P + dy:P + dy + H, P + dx:P + dx + Wd]
                    v = inside & ~np.isnan(Bs[0])
                    if v.sum() < 500: continue
                    sc = np.mean([ncc(A1[b][v], Bs[b][v]) for b in (0, 1)])
                    best = sc if best is None or sc > best else best
        res[f"{i},{j}"] = dict(score=None if best is None else round(best, 4), cover=round(cover, 3))
    return dict(sheet=sid, name=s["name"], cands=res)

def fit():
    """Refit v2: candidates around the catalogue cell (basis "catalogue"); resumes only entries already fitted this way."""
    S = RT.sheets(); M = mosaic(); print("mosaic sheets", len(M), flush=True)
    done = json.loads(OUT.read_text()) if OUT.exists() else {}
    done = {k: v for k, v in done.items() if v.get("basis") == "catalogue"}
    for sid, s in sorted(S.items(), key=lambda kv: kv[1]["name"]):
        if s["name"] in done or not (SC1 / f"{sid}.png").exists(): continue
        basis = RT.catalogue_frame(s)
        if basis is None: continue                                  # odd sheets: no catalogue cell to test
        r = fit_sheet(sid, dict(s, rect=basis), M)
        if r: r["basis"] = "catalogue"; done[s["name"]] = r
        OUT.write_text(json.dumps(done, indent=1, ensure_ascii=False))
    OUT.write_text(json.dumps(done, indent=1, ensure_ascii=False))
    print("fitted", len(done))

def margins(r):
    C = r["cands"]
    if C["0,0"]["score"] is None: return None
    nb = [k for k in C if k != "0,0" and C[k]["score"] is not None]
    if len(nb) < 5: return None
    own = C["0,0"]["score"] - max(C[k]["score"] for k in nb)
    planted = [C[k]["score"] - max(C[x]["score"] for x in ["0,0"] + nb if x != k) for k in nb]
    return own, planted

def score():
    D = json.loads(OUT.read_text()); R = json.loads(ROUTING.read_text())
    L = json.loads((W / "twins-325-561.json").read_text())
    flags = json.loads((W / "flag7-561.json").read_text())["per_sheet"]
    def usable(n):
        v = L.get(n, {}); t = v.get("twins") or []
        return v.get("kind", "").startswith("same") and t and not flags.get(t[0][1]) and t[0][1] not in MISFILED and t[0][1] in flags
    dev = [n for n, p in R["placed"].items() if "cell" not in p and usable(n) and n in D]
    half = lambda n: int(hashlib.sha1(D[n]["sheet"].encode()).hexdigest(), 16) % 2
    H = {0: [n for n in dev if half(n) == 0], 1: [n for n in dev if half(n) == 1]}
    def delta(names):
        pl = [x for n in names if (m := margins(D[n])) for x in m[1]]
        return (max(pl) + 1e-6) if pl else 0.0
    d = {h: delta(H[h]) for h in (0, 1)}
    res = dict(dev=len(dev), halves={h: len(H[h]) for h in (0, 1)}, delta={str(h): round(d[h], 4) for h in (0, 1)})
    conf = contra = noans = planted_tried = planted_conf = 0; pc = []
    for h in (0, 1):
        dl = d[1 - h]
        for n in H[h]:
            m = margins(D[n])
            if m is None: noans += 1; continue
            own, pl = m
            if own >= dl: conf += 1
            elif -own >= dl: contra += 1
            else: noans += 1
            planted_tried += len(pl); hit = [x for x in pl if x >= dl]; planted_conf += len(hit)
            if hit: pc.append(n)
    res.update(true_confirmed=conf, true_contradicted=contra, no_answer=noans, confirmed_share=round(conf / max(1, len(dev)), 3),
               planted_tried=planted_tried, planted_confirmed=planted_conf, planted_sheets=pc)
    ok = planted_conf == 0 and conf / max(1, len(dev)) >= .7 and contra <= 1
    kill = planted_conf > 0 or conf / max(1, len(dev)) < .5
    res["verdict"] = "pass" if ok else ("KILL" if kill else "FAIL")
    res["frozen_delta"] = round(max(d.values()), 4)
    print(json.dumps(res, indent=1, ensure_ascii=False))
    (W / "twin-check-325-score.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))

if __name__ == "__main__":
    {"fit": fit, "score": score}[sys.argv[1]]()
