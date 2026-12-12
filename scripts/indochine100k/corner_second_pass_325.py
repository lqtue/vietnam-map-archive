"""Corner finder v2, second pass (development): on a sheet whose 4 corners fail the opposite-sides check,
find the one corner that disagrees with a rectangle through the other three, predict where it should be,
and run the frozen model again centred on that prediction. Usage: python corner_second_pass_325.py <colab-dir> <names...|S10>"""
import json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image
args = sys.argv[2:]; sys.argv = sys.argv[:2]
import corner_model_325 as M, torch
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "work/placement"))
from vma_place import route_325 as R
D = Path(__file__).resolve().parents[2] / "work/indochine-100k/corner-audit-325"
model = M.UNet(); model.load_state_dict(torch.load(D / "model-v2/model.pt", map_location="cpu")); model.eval()
def flip(a, c):
    if c in ("NE", "SE"): a = a[:, ::-1]
    if c in ("SW", "SE"): a = a[::-1, :]
    return np.ascontiguousarray(a)
def fl(c, x, y):
    if c in ("NE", "SE"): x = 599 - x
    if c in ("SW", "SE"): y = 599 - y
    return x, y
def sim(src, dst):   # similarity src(ground m) -> dst(px), least squares
    zs = np.array([complex(x, -y) for x, y in src]); zd = np.array([complex(*p) for p in dst])
    A = np.c_[zs, np.ones(len(zs))]; a, b = np.linalg.lstsq(A, zd, rcond=None)[0]
    return lambda g: (lambda z: np.array([z.real, z.imag]))(a * complex(g[0], -g[1]) + b)
RAD = 15
def predict_near(img, centre, rad=RAD):
    """4 cuts around centre; each heat map searched only within rad px of centre."""
    out = []
    with torch.no_grad():
        for dx, dy in ((-25, -25), (25, -25), (-25, 25), (25, 25)):
            ox = int(min(max(centre[0] + dx - M.CUT // 2, 0), 600 - M.CUT)); oy = int(min(max(centre[1] + dy - M.CUT // 2, 0), 600 - M.CUT))
            h = model(M.to_t(img[oy:oy + M.CUT, ox:ox + M.CUT])[None])[0].numpy().copy()
            far = (M.XX + ox - centre[0]) ** 2 + (M.YY + oy - centre[1]) ** 2 > rad ** 2
            h[far] = -1e9; x, y, ht = M.peak(h); out.append((x + ox, y + oy, ht))
    a = np.array(out); m = a[:, :2].mean(0)
    return float(m[0]), float(m[1]), float(np.max(np.hypot(a[:, 0] - m[0], a[:, 1] - m[1]))), float(a[:, 2].mean())

def sides(p):
    d = lambda a, b: float(np.hypot(*(p[a] - p[b])))
    pairs = [(d("NW", "NE"), d("SW", "SE")), (d("NW", "SW"), d("NE", "SE")), (d("NW", "SE"), d("NE", "SW"))]
    return max(abs(a - b) / ((a + b) / 2) for a, b in pairs) * 100
S = {s["name"]: s for s in R.sheets().values()}
names = args
if args == ["S10"]:
    rt = json.loads((Path(__file__).resolve().parents[2] / "work/placement/runs/indochine-100k/2026-12-12-route325-v3corners/routing.json").read_text())
    names = [n for n, v in rt["to_person"].items() if any(x.startswith("S10") for x in v)]
out = {}
for n in names:
    s = S[n]; ok = {c: np.array(a["new"]) for c, a in s["audit"].items() if a.get("ok")}
    if len(ok) < 4: print(n, "fewer than 4 corners"); continue
    before = sides(ok); best = None
    for c in ok:                                    # leave one out: which corner fits worst
        f = sim([s["rect"][k] for k in ok if k != c], [ok[k] for k in ok if k != c])
        r = float(np.hypot(*(f(s["rect"][c]) - ok[c])))
        if best is None or r > best[1]: best = (c, r, f(s["rect"][c]))
    c, r, pred = best
    o = json.load(open(D / f"crops/{s['sid'] if 'sid' in s else ''}_{c}.json")) if False else None
    sid = next(k for k, v in R.sheets().items() if v["name"] == n)
    o = json.load(open(D / f"crops/{sid}_{c}.json"))
    img = flip(np.asarray(Image.open(D / f"crops/{sid}_{c}.png").convert("RGB")), c)
    cx, cy = fl(c, pred[0] - o[0], pred[1] - o[1])
    inside = 40 <= cx <= 560 and 40 <= cy <= 560
    if inside:
        x, y, sp, ht = predict_near(img, (cx, cy)); wx, wy = fl(c, x, y); new = np.array([o[0] + wx, o[1] + wy])
        p2 = dict(ok); p2[c] = new; after = sides(p2)
    else: x = y = sp = None; new = None; after = None
    if new is not None: out_to_pred = float(np.hypot(*(new - pred))); old_to_pred = float(np.hypot(*(ok[c] - pred)))
    out[n] = dict(height=None if sp is None else round(ht, 3), corner=c, loo_px=round(r, 1), sides_before=round(before, 2), moved_px=None if new is None else round(float(np.hypot(*(new - ok[c]))), 1),
                  spread=None if sp is None else round(sp, 1), sides_after=None if after is None else round(after, 2),
                  new=None if new is None else new.tolist(), pred=pred.tolist())
    print(n, {k: v for k, v in out[n].items() if k not in ("new", "pred")})
json.dump(out, open(D / "model-v2/second-pass.json", "w"), indent=1, ensure_ascii=False)
