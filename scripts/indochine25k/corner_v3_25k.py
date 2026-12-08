#!/usr/bin/env python3
"""Corner proposer v3 for the 480 px click windows (proposals only; Tuệ's yes/no decides).
Differences from v2: faint thin lines are found by a black top-hat (not a fixed grey cut), gaps up to 8 px are bridged, and the
choice is tied to the thick outer border: the neatline is the innermost long line within 100 px of the thick line on each side.
On a cut side (no thick border) it is the outermost long thin line. Writes corner-proposals-v3.json (None = no answer)."""
import json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import grey_closing, binary_closing, uniform_filter1d

W = Path(__file__).resolve().parents[2] / "work/indochine-25k"
MINLEN, BAND = 90, 100


def lines(mask, axis):
    """long runs along rows (axis=1) / columns (axis=0), gaps <= 8 bridged: [(pos, start, end)], neighbouring rows merged"""
    m = mask if axis == 1 else mask.T
    m = binary_closing(np.pad(m, ((0, 0), (8, 8))), np.ones((1, 9), bool))[:, 8:-8]
    prof = []
    for p in range(m.shape[0]):
        r = np.r_[0, m[p].astype(int), 0]
        d = np.flatnonzero(np.diff(r))
        for s, e in zip(d[::2], d[1::2]):
            if e - s >= MINLEN:
                prof.append((p, int(s), int(e)))
    groups = []
    for r in prof:
        if groups and r[0] - groups[-1][-1][0] <= 2 and abs(r[1] - groups[-1][-1][1]) < 40:
            groups[-1].append(r)
        else:
            groups.append([r])
    return [(float(np.mean([x[0] for x in g])), min(x[1] for x in g), max(x[2] for x in g)) for g in groups]


def propose(img, corner):
    g = np.asarray(img.convert("L"), float)
    top = np.maximum(grey_closing(g, size=(7, 1)) - g, grey_closing(g, size=(1, 7)) - g)
    thin = (top > 35) | (g < 110)
    thick = binary_closing(g < 110, np.ones((1, 5), bool))
    north, west = corner[0] == "N", corner[1] == "W"
    res = {}
    for axis, name, outer_low in ((1, "y", north), (0, "x", west)):
        L = [l for l in lines(thin, axis)]
        T = [l for l in lines(thick, axis) if l[2] - l[1] >= 150]
        if T:       # thick outer border: the neatline is the innermost long line within BAND of it
            tpos = min(l[0] for l in T) if outer_low else max(l[0] for l in T)
            if outer_low:
                near = [l[0] for l in L if 9 < l[0] - tpos <= BAND]
                res[name] = max(near) if near else None
            else:
                near = [l[0] for l in L if 9 < tpos - l[0] <= BAND]
                res[name] = min(near) if near else None
        else:       # cut side: the outermost long thin line
            cand = [l[0] for l in L if l[2] - l[1] >= 150]
            res[name] = (min(cand) if outer_low else max(cand)) if cand else None
    if res["x"] is None or res["y"] is None:
        return None
    return [round(res["x"], 1), round(res["y"], 1)]


if __name__ == "__main__":
    win = json.loads((W / "corner-windows.json").read_text())["windows"]
    out = {}
    for w in win:
        out[str(w["i"])] = propose(Image.open(W / "corner-crops" / f"{w['i']}.png"), w["corner"])
    (W / "corner-proposals-v3.json").write_text(json.dumps(out, indent=1))
    print(sum(v is not None for v in out.values()), "of", len(out), "proposed")
