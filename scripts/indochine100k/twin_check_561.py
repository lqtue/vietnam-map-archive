"""Reverse twin check: each 2nd-edition sheet against the mosaic of placed 1st-edition sheets
(rule: docs/research/cell-rule-corpus.md, step 2; same features, search and delta 0 as twin_check_325.py).
  PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/indochine100k/twin_check_561.py fit
Run from the vma-indochine root."""
import json, sys, importlib.util
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from PIL import Image
from matplotlib.path import Path as MP
REPO = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("T", REPO / "scripts/indochine100k/twin_check_325.py")
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
RT = T.RT; W = T.W; OUT = W / "twin-check-561.json"

def mosaic():
    """1st-edition sheets placed in run v0.10 (automatic or typed), on their run cell."""
    R = json.loads((W / "corpus-indochine-100k-1st-routing.json").read_text())   # the 1st edition of the same corpus run
    M = []
    for sid, s in RT.sheets().items():
        if s["name"] not in R["placed"] or not (T.SC1 / f"{sid}.png").exists(): continue
        f, ok = RT.place(s)
        if f is None: continue
        F1 = json.loads((T.SC1 / f"{sid}.json").read_text())["f"]
        cs = sorted(ok); A = T.affine([s["rect"][c] for c in cs], [ok[c] for c in cs])
        r = s["rect"]; box = (r["NW"][0], r["NE"][0], r["SW"][1], r["NW"][1])
        M.append(dict(name=s["name"], box=box, A=A, f=F1, F=T.feats(np.array(Image.open(T.SC1 / f"{sid}.png").convert("RGB")))))
    return M

def fit():
    trial = json.loads((W / "grid-trial-561-refined.json").read_text())["sheets"]
    M = mosaic(); print("mosaic sheets", len(M), flush=True)
    done = json.loads(OUT.read_text()) if OUT.exists() else {}
    done = {k: v for k, v in done.items() if v.get("basis") == "corpus-v2"}
    P = T.SEARCH
    for s in trial:
        n, sid = s["name"], s["sheet"]
        if n in done or not (T.SC2 / f"{sid}.png").exists(): continue
        f2 = json.loads((T.SC2 / f"{sid}.json").read_text())["f"]
        x0, x1, y0, y1 = [(v - o) * 1000 for v, o in zip(s["frame_km"], (700, 700, 1000, 1000))]
        rect = {"NW": (x0, y1), "NE": (x1, y1), "SE": (x1, y0), "SW": (x0, y0)}
        cs = [c for c in ("NW", "NE", "SE", "SW") if c in s["corners"]]
        B = T.affine([s["corners"][c] for c in cs], [rect[c] for c in cs])       # full-res pixel -> ground m
        rgb = np.array(Image.open(T.SC2 / f"{sid}.png").convert("RGB")); H, Wd = rgb.shape[:2]
        A2 = T.feats(rgb)
        q = np.array([s["corners"][c] for c in ("NW", "NE", "SE", "SW")], float) / f2
        yy, xx = np.mgrid[0:H, 0:Wd]
        inside = ndi.binary_erosion(MP(q).contains_points(np.c_[xx.ravel(), yy.ravel()]).reshape(H, Wd), iterations=T.ERODE)
        ys, xs = np.mgrid[-P:H + P, -P:Wd + P]
        base = np.c_[(xs.ravel() + .5) * f2, (ys.ravel() + .5) * f2, np.ones(xs.size)] @ B
        res = {}
        for i, j in T.CANDS:
            gx = (base[:, 0] + i * T.STEP[0]).reshape(xs.shape); gy = (base[:, 1] + j * T.STEP[1]).reshape(xs.shape)
            Bm = T.sample(M, gx, gy); Bc = Bm[:, P:P + H, P:P + Wd]
            cover = float((~np.isnan(Bc[0][inside])).mean()); best = None
            if cover >= 0.5:
                for dy in range(-P, P + 1):
                    for dx in range(-P, P + 1):
                        Bs = Bm[:, P + dy:P + dy + H, P + dx:P + dx + Wd]; v = inside & ~np.isnan(Bs[0])
                        if v.sum() < 500: continue
                        sc = np.mean([T.ncc(A2[b][v], Bs[b][v]) for b in (0, 1)])
                        best = sc if best is None or sc > best else best
            res[f"{i},{j}"] = dict(score=None if best is None else round(best, 4), cover=round(cover, 3))
        done[n] = dict(sheet=sid, name=n, cands=res, basis="corpus-v2")
        OUT.write_text(json.dumps(done, indent=1, ensure_ascii=False))
    print("fitted", len(done))

if __name__ == "__main__":
    {"fit": fit}[sys.argv[1]]()
