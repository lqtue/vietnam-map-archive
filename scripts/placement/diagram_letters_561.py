#!/usr/bin/env python3
"""Half letter (W / E) and raised 'b' per diagram box, from a small classifier on glyph pixels.
Labels come from structure: on sheets whose diagram fit was accepted (diagram-fit-561.json), each regular box's half is
known. The 40 test sheets (diagram-test-40.json) are left out of training; their eye-read key checks the result.
Writes work/indochine-100k/diagram-letters-561.json."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))
from diagram_boxes import boxes
D = Path("/Users/airm1/Work/Projects/vietnam-map-archive/work/indochine-100k/diagrams-561")
W = Path("work/indochine-100k"); PL = Path("work/placement")
IDS = json.loads(Path("/private/tmp/claude-501/s/783858484331/scratchpad/margin-all.json").read_text())
FIT = json.loads((W / "diagram-fit-561.json").read_text())
TEST = set(json.loads((PL / "diagram-test-40.json").read_text())["test"])
KEY = json.loads((PL / "diagram-test-40-key.json").read_text())["key"]

def lower_glyph(a, bx):
    """Bottom line of the box as a 20x20 ink image; None if the box has one line only (a whole sheet)."""
    x0, y0, x1, y1 = bx["bbox"]; c = a[y0:y1, x0:x1].mean(2)
    h, w = c.shape; pad = max(3, w // 12)
    c = c[pad:h - pad, pad:w - pad]; h, w = c.shape
    ink = c < min(np.median(c) - 45, 170)
    rows = ink.sum(1); occ = np.where(rows > 0)[0]
    if len(occ) == 0: return None
    # split into text lines at the emptiest row near the middle
    mid = range(int(h * .35), int(h * .7)); cut = min(mid, key=lambda r: rows[r]) if len(mid) else h // 2
    lower = ink[cut:]
    if lower.sum() < 15 or rows[cut] > w * .15: return None
    ys, xs = np.where(lower)
    g = lower[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(float)
    if g.shape[0] < h * .12: return None
    im = Image.fromarray((g * 255).astype(np.uint8)).resize((20, 20), Image.BILINEAR)
    v = np.asarray(im, float).ravel() / 255
    return np.r_[v, g.shape[1] / g.shape[0]]

def samples(names, labels_from):
    X, y, meta = [], [], []
    for n in names:
        p = D / f"{IDS[n]}.jpg"
        if not p.exists(): continue
        a = np.asarray(Image.open(p).convert("RGB")); lab = labels_from(n)
        if not lab: continue
        for bx in boxes(a):
            k = (round(bx["dc"]), round(bx["dr"]))
            if k not in lab or lab[k] is None: continue
            f = lower_glyph(a, bx)
            if f is None: continue
            X.append(f); y.append(lab[k]); meta.append((n, k))
    return np.array(X), np.array(y), meta

def fit_labels(n):
    f = FIT.get(n)
    if not f: return None
    return {tuple(map(int, k.split(","))): v[1] for k, v in f["labels"].items()}

def key_labels(n):
    g = KEY[n]; out = {}
    for r in range(3):
        for c in range(3):
            v = g[r][c].rstrip("*")
            out[(c - 1, r - 1)] = v[-1] if v and v[-1] in "WE" else None
    return out

if __name__ == "__main__":
    train = [n for n in FIT if FIT[n] and n not in TEST and n in IDS]
    Xt, yt, _ = samples(train, fit_labels)
    Xk, yk, mk = samples(sorted(TEST), key_labels)
    # nearest class mean after standardising (no extra libraries)
    mu, sd = Xt.mean(0), Xt.std(0) + 1e-6
    Z = (Xt - mu) / sd; cm = {c: Z[yt == c].mean(0) for c in "WE"}
    def predict(X):
        Zx = (X - mu) / sd
        d = np.c_[[np.linalg.norm(Zx - cm[c], axis=1) for c in "WE"]].T
        lab = np.array(list("WE"))[d.argmin(1)]; margin = np.abs(d[:, 0] - d[:, 1])
        return lab, margin
    lt, mt = predict(Xt)
    print("train boxes", len(yt), "W", int((yt == "W").sum()), "E", int((yt == "E").sum()), "train acc", round(float((lt == yt).mean()), 3))
    lk, mkm = predict(Xk)
    print("key boxes", len(yk), "acc", round(float((lk == yk).mean()), 3))
    for q in (0, 2, 4, 6, 8):
        s = mkm >= q; print(" margin >=", q, "answered", int(s.sum()), "wrong", int((lk[s] != yk[s]).sum()))
    np.savez("/private/tmp/claude-501/s/783858484331/scratchpad/letters-model.npz", mu=mu, sd=sd, W=cm["W"], E=cm["E"])
