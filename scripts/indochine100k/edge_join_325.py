"""Does a sheet's edge continue on its neighbour? (rule: docs/research/edge-join-325.md)
  PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/indochine100k/edge_join_325.py stage1
Run from the vma-indochine root. Scans already on disk; no network."""
import glob, json, os, random, sys
from functools import lru_cache
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from PIL import Image
from vma_place import route_325 as RT
from odd_frames_twin_325 import NAMES

Image.MAX_IMAGE_PIXELS = None
W = Path("work/indochine-100k"); RUN = Path("work/placement/runs/indochine-100k/2026-12-14-corpus-f")
MAIN = Path.home() / "Work/Projects/vietnam-map-archive/work/indochine-100k"
STEP, SHIFT, SEED = 34.0, 18, "join"
SETTINGS = [dict(depth=d, sigma=s, ink=i) for d in ((100, 400), (100, 800)) for s in (1, 2) for i in ((0, 1), (1,))]

def affine(src, dst):
    return np.linalg.lstsq(np.c_[np.asarray(src, float), np.ones(len(src))], np.asarray(dst, float), rcond=None)[0]

def sheets():
    """sid -> edition, name, frame (x0, x1, y0, y1 in grid m), ground->full-res pixel, how it was placed, picture."""
    pics = {}
    for f in sorted(glob.glob(str(W / "*/pictures/*.jpg")) + glob.glob(str(W / "*/pics/*.jpg"))):
        if os.path.getsize(f): pics.setdefault(Path(f).name.split(".")[0], f)
    for f in sorted(glob.glob(str(MAIN / "terrain-561/*.png"))): pics.setdefault(Path(f).stem, f)
    R1, R2 = [{v["sheet"]: v for v in json.loads((RUN / f"indochine-100k-{e}/routing.json").read_text())["placed"].values()} for e in ("1st", "2nd")]
    out = {}
    for sid, s in RT.sheets().items():
        _, ok = RT.place(s)
        if sid not in pics or s["rect"] is None or len(ok) < 3: continue
        r = s["rect"]; cs = sorted(ok); meta = json.loads((W / "relief-325" / f"{sid}.json").read_text())
        out[sid] = dict(ed="1st", name=s["name"], box=(r["NW"][0], r["NE"][0], r["SW"][1], r["NW"][1]), A=affine([r[c] for c in cs], [ok[c] for c in cs]),
                        how=R1[sid]["how"] if sid in R1 else None, pic=pics[sid], full=meta["w"])
    sizes = json.loads((W / "publish-561-sizes.json").read_text())
    for t in json.loads((W / "grid-trial-561-v2.json").read_text())["sheets"]:
        sid = t["sheet"]
        if sid not in R2 or sid not in pics or sid not in sizes: continue
        x0, x1, y0, y1 = [(v - o) * 1000 for v, o in zip(t["frame_km"], (700, 700, 1000, 1000))]
        rect = {"NW": (x0, y1), "NE": (x1, y1), "SE": (x1, y0), "SW": (x0, y0)}; cs = [c for c in rect if c in t["corners"]]
        out[sid] = dict(ed="2nd", name=t["name"], box=(x0, x1, y0, y1), A=affine([rect[c] for c in cs], [t["corners"][c] for c in cs]),
                        how="automatic", pic=pics[sid], full=sizes[sid][0])
    return out

@lru_cache(maxsize=None)
def rgb(pic, full):
    """The picture at about 34 m a pixel (full scans are about 8.5 m), and its scale against the full scan."""
    im = Image.open(pic).convert("RGB")
    assert .2 < im.width / full < .55, (pic, im.width, full)
    im = im.reduce(max(1, round(4 * im.width / full)))
    return np.asarray(im), im.width / full

def profile(s, side, lo, hi, box, depth):
    """Ink along one edge of a sheet placed in `box`, from lo to hi (grid m), averaged over the strip just inside."""
    x0, x1, y0, y1 = box; bx0, _, by0, _ = s["box"]
    along = np.arange(lo, hi, STEP); deep = np.arange(depth[0], depth[1], STEP)
    a, d = np.meshgrid(along, deep, indexing="ij")
    X, Y = {"E": (x1 - d, a), "W": (x0 + d, a), "N": (a, y1 - d), "S": (a, y0 + d)}[side]
    p = np.stack([X.ravel() - x0 + bx0, Y.ravel() - y0 + by0, np.ones(X.size)], 1) @ s["A"]
    a3, k = rgb(s["pic"], s["full"])
    r, g, b = [ndi.map_coordinates(a3[..., c], [p[:, 1] * k, p[:, 0] * k], output=np.float32, order=1, mode="nearest").reshape(a.shape) / 255 for c in range(3)]
    return np.stack([(1 - (r + g + b) / 3).mean(1), (b - (r + g) / 2).mean(1)])

OPPOSITE = {"E": "W", "W": "E", "N": "S", "S": "N"}

def shared(a, b, side):
    i = (2, 3) if side in "EW" else (0, 1)
    return max(a[i[0]], b[i[0]]), min(a[i[1]], b[i[1]])

def join(A, abox, B, bbox, side, st):
    """Score of B (placed in bbox) as the neighbour on `side` of A (placed in abox); None if they share under 10 km."""
    lo, hi = shared(abox, bbox, side)
    if hi - lo < 10000: return None
    P = [profile(A, side, lo, hi, abox, st["depth"]), profile(B, OPPOSITE[side], lo, hi, bbox, st["depth"])]
    p, q = [ndi.gaussian_filter1d(x, st["sigma"], axis=1) - ndi.gaussian_filter1d(x, 15, axis=1) for x in P]
    n = p.shape[1]; best = -1.0
    for d in range(-SHIFT, SHIFT + 1):
        u = p[:, max(0, d):n + min(0, d)]; v = q[:, max(0, -d):n + min(0, -d)]
        u = u - u.mean(1, keepdims=True); v = v - v.mean(1, keepdims=True)
        c = (u * v).sum(1) / np.sqrt((u * u).sum(1) * (v * v).sum(1) + 1e-12)
        best = max(best, float(np.mean(c[list(st["ink"])])))
    return best

def side_of(a, b):
    ox = min(a[1], b[1]) - max(a[0], b[0]); oy = min(a[3], b[3]) - max(a[2], b[2])
    for side, gap, run in (("E", b[0] - a[1], oy), ("W", a[0] - b[1], oy), ("N", b[2] - a[3], ox), ("S", a[2] - b[3], ox)):
        if abs(gap) <= 1500 and run > 10000: return side

def covers(a, b):
    ox = min(a[1], b[1]) - max(a[0], b[0]); oy = min(a[3], b[3]) - max(a[2], b[2])
    return max(0, ox) * max(0, oy) / ((b[1] - b[0]) * (b[3] - b[2]))

def moved(box, to, side):
    """`box` moved so that it sits where `to` sits, keeping its own size; the edge facing back stays on the neat line."""
    w, h = box[1] - box[0], box[3] - box[2]
    x0 = to[1] - w if side == "W" else to[0]; y0 = to[3] - h if side == "S" else to[2]
    return (x0, x0 + w, y0, y0 + h)

def draw(S):
    use = sorted(s for s, v in S.items() if v["how"] == "automatic" and v["name"] not in NAMES)
    cand = [(a, b) for a in use for b in use if a < b and "1st" in (S[a]["ed"], S[b]["ed"]) and side_of(S[a]["box"], S[b]["box"])]
    rng = random.Random(SEED); rng.shuffle(cand); used, pairs = set(), []
    for a, b in cand:
        if a in used or b in used: continue
        if rng.random() < .5: a, b = b, a
        pairs.append((a, b)); used |= {a, b}
        if len(pairs) == 60: break
    false = []
    for a, b in pairs:
        side = side_of(S[a]["box"], S[b]["box"]); others = [c for c in use if c not in (a, b)]; rng.shuffle(others); got = []
        for c in others:
            box = moved(S[c]["box"], S[b]["box"], side); lo, hi = shared(S[a]["box"], box, side)
            if hi - lo < 10000 or covers(S[c]["box"], S[b]["box"]) > .2 or covers(S[c]["box"], S[a]["box"]) > .2: continue
            got.append((c, box))
            if len(got) == 20: break
        false.append(got)
    return pairs, false

def stage1():
    out = W / "edge-join-325.json"; assert not out.exists(), "stage 1 is scored once"
    S = sheets(); pairs, false = draw(S); assert len(pairs) == 60 and all(len(f) == 20 for f in false), (len(pairs), [len(f) for f in false])
    def run(idx, st):
        rows = []
        for i in idx:
            a, b = pairs[i]; side = side_of(S[a]["box"], S[b]["box"])
            rows.append(dict(a=S[a]["name"], b=S[b]["name"], side=side, true=join(S[a], S[a]["box"], S[b], S[b]["box"], side, st),
                             false=[join(S[a], S[a]["box"], S[c], box, side, st) for c, box in false[i]]))
        return rows
    first = lambda rows: sum(r["true"] > max(r["false"]) for r in rows)
    lead = lambda rows: float(np.median([r["true"] - max(r["false"]) for r in rows]))
    tune = []
    for st in SETTINGS:
        rows = run(range(30), st); tune.append((first(rows), lead(rows), st, rows)); print("tune", st, first(rows), round(lead(rows), 3), flush=True)
    _, _, st, rows = max(tune, key=lambda t: t[:2])
    F = max(x for r in rows for x in r["false"])
    held = run(range(30, 60), st)
    res = dict(settings=st, F=round(F, 4), tune_first=first(rows), held_first=first(held), held_true_above_F=sum(r["true"] > F for r in held),
               held_false_above_F=sum(x > F for r in held for x in r["false"]), held_true_median=round(float(np.median([r["true"] for r in held])), 3),
               held_false_median=round(float(np.median([x for r in held for x in r["false"]])), 3))
    res["verdict"] = "pass" if res["held_first"] >= 24 and res["held_true_above_F"] >= 15 and res["held_false_above_F"] <= 3 else "kill"
    out.write_text(json.dumps(dict(result=res, tune=[dict(first=f, lead=l, settings=s) for f, l, s, _ in tune], held=held), indent=1, ensure_ascii=False))
    print(json.dumps(res, indent=1))

if __name__ == "__main__":
    {"stage1": stage1}[sys.argv[1]]()
