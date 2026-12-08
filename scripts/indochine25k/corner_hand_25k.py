#!/usr/bin/env python3
"""Corner proposals for the 25k check page: Claude's by-eye reading of each window (crop pixels), snapped to the nearest
long thin line within SNAP px on each axis. Proposals only: the owner's yes/no and click decide.
Writes check-proposals.json  {window index: [x, y]}  (windows from check-windows.json; crops from check-crops/ else corner-crops/)."""
import json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import grey_closing
import corner_v3_25k as C

W = Path(__file__).resolve().parents[2] / "work/indochine-25k"
SNAP = 14
HAND = {
    0: (243, 238), 1: (382, 236), 2: (370, 110), 3: (227, 242),
    4: (197, 237), 5: (242, 238), 6: (242, 285), 7: (193, 240),
    8: (172, 198), 9: (295, 238), 10: (280, 240), 11: (155, 68),
    12: (137, 308), 13: (175, 238), 14: (242, 161), 15: (125, 37),
    16: (243, 238), 17: (335, 238), 18: (328, 305), 19: (193, 242),
    20: (178, 238), 21: (240, 238), 22: (240, 238), 23: (165, 58),
    24: (52, 238), 25: (316, 338), 26: (320, 120), 27: (240, 242),
    28: (243, 238), 29: (330, 238), 30: (325, 240), 31: (210, 238),
    32: (185, 312), 33: (290, 306), 34: (298, 238), 35: (200, 245),
    36: (175, 292), 37: (272, 238), 38: (270, 240), 39: (165, 128),
    40: (176, 238), 41: (300, 208), 42: (298, 238), 43: (176, 238),
    44: (243, 238), 45: (328, 238), 46: (328, 238), 47: (240, 238),
    48: (147, 392), 49: (240, 238), 50: (242, 308), 51: (150, 110),
    52: (203, 238), 53: (242, 238), 54: (242, 238), 55: (200, 238),
    56: (335, 335), 57: (326, 322), 58: (326, 150), 59: (336, 156),
    60: (178, 228), 61: (240, 190), 62: (240, 238), 63: (190, 242),
}


def crop_path(i):
    p = W / "check-crops" / f"{i}.png"
    return p if p.exists() else W / "corner-crops" / f"{i}.png"


def snap(img, a):
    g = np.asarray(img.convert("L"), float)
    top = np.maximum(grey_closing(g, size=(7, 1)) - g, grey_closing(g, size=(1, 7)) - g)
    thin = (top > 35) | (g < 110)
    C.MINLEN = 60
    V = [l[0] for l in C.lines(thin, 0)]
    H = [l[0] for l in C.lines(thin, 1)]
    def near(vals, v):
        c = [x for x in vals if abs(x - v) <= SNAP]
        return min(c, key=lambda x: abs(x - v)) if c else None
    sx, sy = near(V, a[0]), near(H, a[1])
    return [round(sx if sx is not None else a[0], 1), round(sy if sy is not None else a[1], 1)], (sx is not None, sy is not None)


if __name__ == "__main__":
    out, stat = {}, {}
    for i, a in HAND.items():
        p, s = snap(Image.open(crop_path(i)), a)
        out[str(i)] = p; stat[i] = s
    (W / "check-proposals.json").write_text(json.dumps(out, indent=1))
    print("snapped both axes:", sum(all(v) for v in stat.values()), "of", len(stat), "; neither:", [i for i, v in stat.items() if not any(v)])
