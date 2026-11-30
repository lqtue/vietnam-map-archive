"""Find the printed grade label inside a tick crop (no OCR here).

Glyph-sized dark blobs (12-60 px tall) are chained left to right along a row. The chains with the
most glyphs are the label candidates. A label also tells us its shape: a full label is
n digits + the raised g + 2 minute digits; a whole-grade label has no minute digits; a stacked label
has a second line under the first. tick_reader uses these to read stacked labels, and to accept a
whole-grade read only when the crop really has no minutes."""
import numpy as np
from scipy import ndimage as ndi

WHOLE_DIGITS = {"longitude": 3, "latitude": 2}


def blobs(g, max_w=60):
    lab, _ = ndi.label(g < 140, structure=np.ones((3, 3)))
    out = []
    for i, sl in enumerate(ndi.find_objects(lab), 1):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if 12 <= h <= 60 and w <= max_w and (lab[sl] == i).sum() >= 15:
            out.append((sl[1].start, sl[0].start, w, h))
    return out


def chains(g, bl=None):
    """Row chains of >= 3 glyph blobs, longest first: list of lists of (x, y, w, h)."""
    bl = blobs(g) if bl is None else bl
    found = []
    for (x, y, w, h) in bl:
        cy = y + h / 2
        row = sorted(b for b in bl if abs(b[1] + b[3] / 2 - cy) < h * 0.9)
        cur = [row[0]]
        for b in row[1:]:
            if b[0] - (cur[-1][0] + cur[-1][2]) < 2.0 * b[3]:
                cur.append(b)
            else:
                found.append(cur)
                cur = [b]
        found.append(cur)
    uniq = {tuple(c): c for c in found if len(c) >= 3}
    return sorted(uniq.values(), key=len, reverse=True)


def box(chain):
    return (min(b[0] for b in chain), min(b[1] for b in chain),
            max(b[0] + b[2] for b in chain), max(b[1] + b[3] for b in chain))


def second_line_box(chain, g):
    """Box (x0, y0, x1, y1) of the glyph ink just under the label, or None. Fused digits (40) make
    blobs wider than a glyph, so this looks at blobs up to 120 px wide: two blobs, or one of digit
    height."""
    bl = blobs(g, 120)
    x0, y0, x1, y1 = box(chain)
    h = y1 - y0
    under = [b for b in bl if y1 - h * 0.2 < b[1] < y1 + 2.0 * h and b[0] < x1 + h and b[0] + b[2] > x0 - h]
    if len(under) >= 2 or any(b[3] >= 0.6 * h for b in under):
        return (min(b[0] for b in under), min(b[1] for b in under),
                max(b[0] + b[2] for b in under), max(b[1] + b[3] for b in under))
    return None


def has_second_line(chain, g):
    """True when glyph ink sits just under the label (stacked label)."""
    return second_line_box(chain, g) is not None


def looks_whole_only(chain, g, axis):
    """No minute digits: about n digits + g, and nothing under it."""
    return len(chain) <= WHOLE_DIGITS[axis] + 2 and not has_second_line(chain, g)
