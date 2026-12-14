"""Steps 5 and 6 of the 2nd-edition run: join check (cached corner windows) and relief check. Warnings only.
Rule: ../gates/warnings-561.md (committed before the first run)."""
from __future__ import annotations
import json, random
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import uniform_filter1d

WIN = Path("/Users/airm1/Work/Projects/vietnam-map-archive/work/indochine-100k/corner-refine-561")
S0, S1, STEP = 0.15, 2.0, 0.01            # km along the edge
D0, D1 = 0.04, 0.14                        # km inside each sheet
MAXLAG, MIN_CORR, MIN_SD, WARN_M = 25, 0.3, 2.0, 100.0
POOL = (514.0, -27.0)

def px(sheet, X, Y):
    x0, x1, y0, y1 = sheet["rect"]; c = sheet["corners"]
    u = (np.asarray(X) - x0) / (x1 - x0); v = (y1 - np.asarray(Y)) / (y1 - y0)
    nw, ne, se, sw = (np.array(c[k]) for k in ("NW", "NE", "SE", "SW"))
    top = nw[:, None] * (1 - u) + ne[:, None] * u; bot = sw[:, None] * (1 - u) + se[:, None] * u
    return top * (1 - v) + bot * v                                   # 2 x n

_cache = {}
def window(sid, corner):
    k = (sid, corner)
    if k not in _cache:
        p = WIN / f"{sid}_{corner}.png"; j = WIN / f"{sid}_{corner}.json"
        _cache[k] = None if not p.exists() else (np.asarray(Image.open(p).convert("L"), float), json.loads(j.read_text()))
    return _cache[k]

def profile(sheet, corner, Xs, Ys, nx, ny):
    w = window(sheet["sheet"], corner)
    if w is None: return None
    img, (ox, oy) = w; acc = []
    for d in np.linspace(D0, D1, 6):
        P = px(sheet, Xs + nx * d, Ys + ny * d)
        x = np.round(P[0] - ox).astype(int); y = np.round(P[1] - oy).astype(int)
        if x.min() < 0 or y.min() < 0 or x.max() >= img.shape[1] or y.max() >= img.shape[0]: return None
        acc.append(255 - img[y, x])
    p = np.mean(acc, 0)
    return p - uniform_filter1d(p, 25)

def best_shift(a, b):
    best = (0, -2.0)
    for lag in range(-MAXLAG, MAXLAG + 1):
        p, q = (a[lag:], b[:len(b) - lag]) if lag >= 0 else (a[:lag], b[-lag:])
        if len(p) < 60 or p.std() == 0 or q.std() == 0: continue
        c = float(np.corrcoef(p, q)[0, 1])
        if c > best[1]: best = (lag, c)
    return best

def pairs(sheets):
    out = []; names = list(sheets)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            A, B = sheets[a]["rect"], sheets[b]["rect"]
            for (ea, eb, axis) in ((1, 0, "x"), (0, 1, "x"), (3, 2, "y"), (2, 3, "y")):
                if abs(A[ea] - B[eb]) > 1e-6: continue
                lo, hi = (max(A[2], B[2]), min(A[3], B[3])) if axis == "x" else (max(A[0], B[0]), min(A[1], B[1]))
                if hi - lo > 1.0: out.append((a, b, axis, A[ea], lo, hi, ea))
    return out

def score_pair(sheets, a, b, axis, at, lo, hi, ea, plant_m=0.0):
    """Compare a and b along their shared edge at both ends. plant_m shifts b's profile along the edge."""
    ends = []
    for end, sgn in ((hi, -1), (lo, +1)):            # walk inward from each end of the shared segment
        s = end + sgn * np.arange(S0, S1, STEP)
        if axis == "x":                              # vertical edge at x = at
            Xs, Ys = np.full_like(s, at), s
            na = (-1, 0) if ea == 1 else (1, 0)      # a lies west of the edge if its east side (1) is the edge
            nb = (-na[0], 0)
            ca = ("NE" if end == hi else "SE") if ea == 1 else ("NW" if end == hi else "SW")
            cb = ("NW" if end == hi else "SW") if ea == 1 else ("NE" if end == hi else "SE")
        else:                                        # horizontal edge at y = at
            Xs, Ys = s, np.full_like(s, at)
            na = (0, -1) if ea == 3 else (0, 1)
            nb = (0, -na[1])
            ca = ("NE" if end == hi else "NW") if ea == 3 else ("SE" if end == hi else "SW")
            cb = ("SE" if end == hi else "SW") if ea == 3 else ("NE" if end == hi else "NW")
        # both sheets must have their corner at this end
        A, B = sheets[a]["rect"], sheets[b]["rect"]
        if axis == "x" and not (any(abs(end - v) < 1e-6 for v in A[2:]) and any(abs(end - v) < 1e-6 for v in B[2:])): continue
        if axis == "y" and not (any(abs(end - v) < 1e-6 for v in A[:2]) and any(abs(end - v) < 1e-6 for v in B[:2])): continue
        off = plant_m / 1000.0
        pa = profile(sheets[a], ca, Xs, Ys, *na)
        pb = profile(sheets[b], cb, Xs + (off if axis == "y" else 0), Ys + (off if axis == "x" else 0), *nb)
        if pa is None or pb is None: ends.append(None); continue
        lag, c = best_shift(pa, pb)
        ends.append(dict(shift_m=abs(lag) * STEP * 1000, corr=round(c, 3),
                         counted=bool(c >= MIN_CORR and pa.std() > MIN_SD and pb.std() > MIN_SD)))
    counted = [e["shift_m"] for e in ends if e and e["counted"]]
    if not counted: return dict(score_m=None, warn=None, ends=ends)
    m = float(np.median(counted)); return dict(score_m=round(m), warn=m > WARN_M, ends=ends)

def load(trial, routing):
    T = json.loads(Path(trial).read_text())["sheets"]
    T = T if isinstance(T, dict) else {s["sheet"]: s for s in T}
    R = json.loads(Path(routing).read_text())
    sheets = {}
    for n, v in R["placed"].items():
        e = T[v["sheet"]]; c = e["corners"]; c = json.loads(c.replace("'", '"')) if isinstance(c, str) else c
        rect = e["rect_km"]; rect = json.loads(rect) if isinstance(rect, str) else rect
        sheets[n] = dict(sheet=e["sheet"], corners=c, rect=rect)
    return sheets

def relief(terrain_glob_dir: Path, routing):
    R = json.loads(Path(routing).read_text()); rel = {}
    for f in sorted(Path(terrain_glob_dir).glob("terrain-grid-561.part*.json")):
        for r in json.loads(f.read_text()): rel[r["sheet"]] = r
    out = {}
    for n, v in R["placed"].items():
        r = rel.get(v["sheet"])
        if not r: out[n] = "no witness"; continue
        far = np.hypot(r["east_m"] - POOL[0], r["north_m"] - POOL[1])
        out[n] = "warn" if (not r["accepted"]) or far > 250 else "ok"
    return out

def run(trial, routing, terrain_dir, harm, seed=20261212):
    sheets = load(trial, routing); P = pairs(sheets); rng = random.Random(seed)
    clean, planted, rows = [], [], []
    for p in P:
        a, b = p[0], p[1]
        r = score_pair(sheets, *p); r.update(a=a, b=b); rows.append(r)
        if a not in harm and b not in harm:
            clean.append(r)
            planted.append(score_pair(sheets, *p, plant_m=200.0 * rng.choice((-1, 1))))
    sc = [r for r in clean if r["warn"] is not None]; sp = [r for r in planted if r["warn"] is not None]
    false = sum(r["warn"] for r in sc); caught = sum(r["warn"] for r in sp)
    test = dict(pairs=len(P), clean_pairs=len(clean), clean_scored=len(sc), false_warnings=false,
                false_share=round(false / max(1, len(sc)), 3), planted_scored=len(sp), planted_caught=caught,
                planted_share=round(caught / max(1, len(sp)), 3), coverage=round(len(sc) / max(1, len(clean)), 3))
    test["verdict"] = "pass" if (test["false_share"] <= .10 and test["planted_share"] >= .80 and test["coverage"] >= .5) else "FAIL"
    rel = relief(terrain_dir, routing)
    hw = sum(1 for n in harm if rel.get(n) == "warn"); ow = sum(1 for n, v in rel.items() if v == "warn" and n not in harm)
    relief_summary = dict(warn=sum(v == "warn" for v in rel.values()), ok=sum(v == "ok" for v in rel.values()),
                          no_witness=sum(v == "no witness" for v in rel.values()),
                          warn_on_placed_harm=hw, warn_on_others=ow)
    per_sheet = {n: {"relief": rel[n], "join": []} for n in sheets}
    for r in rows:
        tag = "not validated" if test["verdict"] != "pass" else None
        for n, o in ((r["a"], r["b"]), (r["b"], r["a"])):
            per_sheet[n]["join"].append(dict(neighbour=o, score_m=r["score_m"], warn=r["warn"], status=tag))
    return dict(join_test=test, relief=relief_summary, per_sheet=per_sheet)
