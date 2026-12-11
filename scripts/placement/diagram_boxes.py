"""Find the boxes of an assembly diagram from its ruled lines, whatever their sizes. No OCR here.
boxes(rgb array) -> list of {"bbox": [x0,y0,x1,y1], "hatched": bool, "dc": float, "dr": float} relative to the
hatched (own) box, in box units (unit = median small-box width/height), or [] if no diagram is found."""
import numpy as np
from scipy import ndimage as ndi

def boxes(a, L=25):
    g = a.mean(2); bg = ndi.median_filter(g, size=31); dark = g < np.minimum(bg - 45, 170)
    h_lines = ndi.binary_opening(dark, structure=np.ones((1, L)))      # keeps long horizontal strokes only
    v_lines = ndi.binary_opening(dark, structure=np.ones((L, 1)))
    # a ruled line is broken where digits crowd it: bridge gaps along its own direction, then grow it slightly
    dh = ndi.binary_dilation(dark, structure=np.ones((3, 1))); dv = ndi.binary_dilation(dark, structure=np.ones((1, 3)))
    h_lines = ndi.binary_closing(ndi.binary_dilation(h_lines, structure=np.ones((3, 1))), structure=np.ones((1, 31)))
    v_lines = ndi.binary_closing(ndi.binary_dilation(v_lines, structure=np.ones((1, 3))), structure=np.ones((31, 1)))
    lines = ndi.binary_dilation(h_lines | v_lines, iterations=2)
    lab, n = ndi.label(lines)
    best = None
    for i, sl in enumerate(ndi.find_objects(lab), 1):
        hh, ww = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if 90 <= ww <= 420 and 90 <= hh <= 420 and 0.5 <= ww / hh <= 2.2:
            score = (lab[sl] == i).sum()
            if best is None or score > best[0]: best = (score, sl, i)
    if not best: return []
    _, sl, i = best
    grid = lab[sl] == i
    cells, m = ndi.label(~grid)
    out = []
    for j, s2 in enumerate(ndi.find_objects(cells), 1):
        y0, y1, x0, x1 = s2[0].start, s2[0].stop, s2[1].start, s2[1].stop
        touches = y0 == 0 or x0 == 0 or y1 == grid.shape[0] or x1 == grid.shape[1]
        if touches or (x1 - x0) < 20 or (y1 - y0) < 20: continue
        inner = dark[sl][y0 + 3:y1 - 3, x0 + 3:x1 - 3]
        q = max(3, min(inner.shape) // 4)                                 # hatching reaches the box corners; text does not
        ink = float(np.mean([inner[:q, :q].mean(), inner[:q, -q:].mean(), inner[-q:, :q].mean(), inner[-q:, -q:].mean()])) if inner.size else 0.0
        out.append({"bbox": [x0 + sl[1].start, y0 + sl[0].start, x1 + sl[1].start, y1 + sl[0].start], "ink": ink})
    if len(out) < 3: return []
    uw = float(np.median([b["bbox"][2] - b["bbox"][0] for b in out])); uh = float(np.median([b["bbox"][3] - b["bbox"][1] for b in out]))
    own = max(out, key=lambda b: b["ink"])
    cx = lambda b: (b["bbox"][0] + b["bbox"][2]) / 2; cy = lambda b: (b["bbox"][1] + b["bbox"][3]) / 2
    dx = [abs(cx(a) - cx(b)) for a in out for b in out if abs(cy(a) - cy(b)) < uh / 3 and 0.7 * uw < abs(cx(a) - cx(b)) < 1.6 * uw]
    dy = [abs(cy(a) - cy(b)) for a in out for b in out if abs(cx(a) - cx(b)) < uw / 3 and 0.7 * uh < abs(cy(a) - cy(b)) < 1.6 * uh]
    pw, ph = (float(np.median(dx)) if dx else uw), (float(np.median(dy)) if dy else uh)   # box pitch, line included
    for b in out:
        b["hatched"] = b is own
        b["w_units"] = round((b["bbox"][2] - b["bbox"][0] + pw - uw) / pw, 2); b["h_units"] = round((b["bbox"][3] - b["bbox"][1] + ph - uh) / ph, 2)
        b["dc"] = round((cx(b) - cx(own)) / pw, 2); b["dr"] = round((cy(b) - cy(own)) / ph, 2)
    return out
