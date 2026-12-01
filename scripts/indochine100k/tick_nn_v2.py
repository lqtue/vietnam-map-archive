"""v2 of the tick-label reader: new functions only; tick_nn.py, train_tick_nn.py and calibrate_nn.py stay as they were.

candidates_v2: rank glyph chains by where the label sits and what it looks like (not by length).
The crop windows (indochine100k_georef.tick_label) put the tick at the middle of the crop along the
edge, so a label chain's centre along the edge is near the middle. Only when the crop has the full
window along the edge (not clipped by the strip end). Other cues: one glyph height, a raised G, a
digit count near the label's.
"""
import numpy as np

import tick_locate
WHOLE = {"longitude": (3, 100, 130), "latitude": (2, 10, 27)}  # same as tick_nn.WHOLE (no torch import here)

FULL_ALONG = {"longitude": (540, 800), "latitude": (500,)}  # crop size along the edge when not clipped


def chain_features(ch, g, axis):
    h, w = g.shape
    hs = np.array([b[3] for b in ch], float)
    cy = np.array([b[1] + b[3] / 2 for b in ch], float)
    med = float(np.median(hs))
    tall = hs[hs >= 0.7 * med]
    cv = float(tall.std() / med)
    sup = bool(np.any((cy < np.median(cy) - 0.2 * med) & (hs < 0.95 * hs.max())))
    x0, y0, x1, y1 = tick_locate.box(ch)
    along, extent = ((x0 + x1) / 2, w) if axis == "longitude" else ((y0 + y1) / 2, h)
    full = extent in FULL_ALONG[axis]
    off = abs(along - extent / 2) / extent if full else None
    return {"cv": cv, "sup": sup, "off": off, "n": len(ch), "h": med}


def score_v2(ch, g, axis):
    f = chain_features(ch, g, axis)
    n = WHOLE[axis][0]
    s = 3.0 * f["cv"] + 0.15 * abs(f["n"] - (n + 3))
    s += -1.5 if f["sup"] else 0.0
    s += 6.0 * f["off"] if f["off"] is not None else 0.0
    return s


def split_chain(c):
    """Cut a chain where the gap between glyphs exceeds one glyph height (the label vs 'E. Paris' beside it)."""
    h = float(np.median([b[3] for b in c]))
    out, cur = [], [c[0]]
    for b in c[1:]:
        if b[0] - (cur[-1][0] + cur[-1][2]) > 1.0 * h:
            out.append(cur); cur = []
        cur.append(b)
    out.append(cur)
    return out


def candidates_v2(g, axis, top=3):
    """Glyph chains (3-12 blobs) that could be the label, best first by position, glyph height and the raised G."""
    ch = [p for c in tick_locate.chains(g) for p in split_chain(c) if 3 <= len(p) <= 12]
    return sorted(ch, key=lambda c: score_v2(c, g, axis))[:top]
