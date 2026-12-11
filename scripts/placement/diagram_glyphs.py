"""Read the half (W / E / none) and the raised 'b' in each assembly-diagram box from glyph shapes (no OCR).
Box layout (2nd edition): number on the top line, a small raised 'b' after it for the western column, the half letter
centred on the bottom line; a whole sheet prints its number alone."""
import numpy as np
from scipy import ndimage as ndi

def _ink(c):
    g = c.mean(2) if c.ndim == 3 else c
    t = min(np.median(g) - 45, 170)
    return g < t

def glyphs(crop):
    """crop: RGB box interior. Returns dict(half, b, parts) with half in {'W','E',None} and b in {True, False}."""
    h, w = crop.shape[:2]
    m = _ink(crop)
    m[:, :max(2, w // 25)] = False; m[:, -max(2, w // 25):] = False      # drop the box's own ruled lines
    m[:max(2, h // 25), :] = False; m[-max(2, h // 25):, :] = False
    lab, n = ndi.label(m)
    comps = []
    for i, sl in enumerate(ndi.find_objects(lab), 1):
        ys, xs = sl; hh, ww = ys.stop - ys.start, xs.stop - xs.start
        area = int((lab[sl] == i).sum())
        if hh < h * 0.08 or area < 12: continue                           # specks
        if ww > w * 0.8 or hh > h * 0.8: continue                         # hatching blobs, frame pieces
        comps.append(dict(y0=ys.start, y1=ys.stop, x0=xs.start, x1=xs.stop, h=hh, w=ww, area=area))
    if not comps: return dict(half=None, b=False, ntop=0, nbot=0, lines=0)
    cy = sorted((c["y0"] + c["y1"]) / 2 for c in comps)
    if cy[-1] - cy[0] < h * 0.25:                                         # one line only: a whole sheet
        top, bot, lines = comps, [], 1
    else:
        cut = (cy[0] + cy[-1]) / 2
        top = [c for c in comps if (c["y0"] + c["y1"]) / 2 < cut]; bot = [c for c in comps if (c["y0"] + c["y1"]) / 2 >= cut]
        lines = 2
    half = None
    if bot:
        x0 = min(c["x0"] for c in bot); x1 = max(c["x1"] for c in bot)
        y0 = min(c["y0"] for c in bot); y1 = max(c["y1"] for c in bot)
        bw, bh = x1 - x0, y1 - y0
        if bh > h * 0.15:
            half = "W" if bw / bh > 1.05 else "E"
    b = False
    if top:
        base = np.median([c["y1"] for c in top]); hgt = np.median([c["h"] for c in top])
        right = max(top, key=lambda c: c["x1"])
        if right["y1"] < base - 0.3 * hgt and 0.35 * hgt <= right["h"] < 0.9 * hgt: b = True
    return dict(half=half, b=b, ntop=len(top), nbot=len(bot), lines=lines)
