"""Local Tesseract reader for the printed grade figure beside a graticule tick.

read_grade(image) -> float or None. No network. Ticks are every 0.1 grade, so a
value is accepted only as 100-130 whole grades with decimals in tenths.
Self-check: tick_reader.py <crops dir> (crop file name prefix, 6 chars, is the key
in work/indochine-100k/tick-labels.json).
"""
import json
import re
import sys
from pathlib import Path

import pytesseract
from PIL import Image, ImageOps

CONFIG = "-c tessedit_char_whitelist=0123456789gG.,"


def parse(text, axis=None):
    """Whole digits, a g mark the OCR may read as a digit, 2 decimals in tenths.

    Longitude: 3 whole digits (100-130). Latitude: 2 whole digits (10-27), printed
    like 20g,40. axis=None tries both."""
    d = re.sub(r"\D", "", text)
    if len(d) < 4:
        return None
    dec = int(d[-2:])
    if dec % 10:
        return None
    for ax, n, lo, hi in (("longitude", 3, 100, 130), ("latitude", 2, 10, 27)):
        if axis in (None, ax) and len(d) >= n + 2 and lo <= int(d[:n]) <= hi:
            return int(d[:n]) + dec / 100
    return None


def parse_whole(text, axis=None):
    """Whole grade only (114g, no minutes): n digits, or n+1 when the g is read as a digit.
    Weaker than parse(); read_grade uses it only when no full value was read."""
    d = re.sub(r"\D", "", text)
    for ax, n, lo, hi in (("longitude", 3, 100, 130), ("latitude", 2, 10, 27)):
        if axis in (None, ax) and len(d) in (n, n + 1) and lo <= int(d[:n]) <= hi:
            return float(int(d[:n]))
    return None


def variants(im):
    g = im.convert("L")
    big = lambda s: g.resize((g.width * s, g.height * s))
    yield big(2)
    yield big(3)
    yield ImageOps.autocontrast(big(3))
    yield big(3).point(lambda p: 255 if p > 128 else 0)


def read_grade(im, axis=None, whole_ok=False):
    whole = None
    for v in variants(im):
        for psm in (7, 6):
            t = pytesseract.image_to_string(v, config=f"--psm {psm} {CONFIG}")
            lines = t.strip().split("\n")
            # a label may be stacked on two lines (14g / 40'): try each line, then all joined
            for line in [lines[0], max(lines, key=lambda s: len(re.sub(r"\D", "", s))), "".join(lines)]:
                val = parse(line, axis)
                if val is not None:
                    return val
                if whole is None and whole_ok:
                    whole = parse_whole(line, axis)
    return whole


if __name__ == "__main__":
    labels = json.loads((Path(__file__).resolve().parents[2]
                         / "work/indochine-100k/tick-labels.json").read_text())
    ok = wrong = empty = other = false = 0
    for f in sorted(Path(sys.argv[1]).glob("*.png")):
        v = read_grade(Image.open(f))
        want = labels.get(f.name[:6])
        if want is None:
            other += 1
            false += v is not None
        elif v is None:
            empty += 1
        elif abs(v - want) < 1e-6:
            ok += 1
        else:
            wrong += 1
            print(f"wrong {f.name[:6]}: want {want} got {v}")
    print(f"labelled {len(labels)}: correct {ok}, wrong {wrong}, empty {empty}; "
          f"non-label {other}: false reads {false}")
