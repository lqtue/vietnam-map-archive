#!/usr/bin/env python3
"""Propose the neatline corner in each 480 px click window: the innermost pair of long axis-aligned dark lines that meet
end to end (the horizontal line starts or ends at the vertical one, and vice versa). Writes corner-proposals.json and a
check sheet. Proposals are for Tuệ's yes/no, never used unchecked."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import binary_dilation

W = Path(__file__).resolve().parents[2] / "work/indochine-25k"
MIN, TOL = 100, 6


def runs(mask, axis):
    """long straight runs along rows (axis=1) or columns (axis=0): (pos, start, end). A row band of 3 absorbs scan tilt."""
    m = binary_dilation(mask, np.ones((3, 1) if axis == 1 else (1, 3), bool))
    m = m if axis == 1 else m.T
    out = []
    for p in range(m.shape[0]):
        r = np.r_[0, m[p].astype(int), 0]
        d = np.flatnonzero(np.diff(r))
        for s, e in zip(d[::2], d[1::2]):
            if e - s >= MIN:
                out.append((p, s, e))
    # one line darkens 2-5 neighbouring rows: keep the darkest middle of each group
    out.sort()
    merged = []
    for r in out:
        if merged and r[0] - merged[-1][-1][0] <= 2 and abs(r[1] - merged[-1][-1][1]) < 30:
            merged[-1].append(r)
        else:
            merged.append([r])
    return [(float(np.mean([x[0] for x in g])), min(x[1] for x in g), max(x[2] for x in g)) for g in merged]


def propose(img, corner):
    g = np.asarray(img.convert("L"), float)
    dark = g < 170
    H = runs(dark, 1)      # (y, x0, x1)
    V = runs(dark, 0)      # (x, y0, y1)
    north, west = corner[0] == "N", corner[1] == "W"
    best = None
    for y, hx0, hx1 in H:
        for x, vy0, vy1 in V:
            # the lines cross (or touch): the neatline runs on past the corner into the frame strip on these sheets
            if not (hx0 - TOL <= x <= hx1 + TOL and vy0 - TOL <= y <= vy1 + TOL):
                continue
            # it must run on along the map side for a good length from the corner
            if (hx1 - x if west else x - hx0) < MIN or (vy1 - y if north else y - vy0) < MIN:
                continue
            score = (y if north else -y) + (x if west else -x)       # innermost
            if best is None or score > best[0]:
                best = (score, x, y)
    return None if best is None else [round(best[1], 1), round(best[2], 1)]


if __name__ == "__main__":
    win = json.loads((W / "corner-windows.json").read_text())["windows"]
    out, tiles = {}, []
    for w in win:
        im = Image.open(W / "corner-crops" / f"{w['i']}.png").convert("RGB")
        p = propose(im, w["corner"])
        out[w["i"]] = p
        t = im.copy(); d = ImageDraw.Draw(t)
        if p:
            x, y = p; d.line((x, y - 30, x, y + 30), fill=(255, 0, 0), width=2); d.line((x - 30, y, x + 30, y), fill=(255, 0, 0), width=2)
        tiles.append(t.resize((240, 240)))
    (W / "corner-proposals.json").write_text(json.dumps(out, indent=1))
    sh = Image.new("RGB", (240 * 8, 240 * 8), "white")
    for i, t in enumerate(tiles):
        sh.paste(t, ((i % 8) * 240, (i // 8) * 240))
    sh.save(W / "_proposals.jpg", quality=85)
    print(sum(v is not None for v in out.values()), "of", len(out), "proposed")
