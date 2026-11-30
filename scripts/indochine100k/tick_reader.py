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


def parse(text):
    """3 whole digits, a g mark the OCR may read as a digit, 2 decimals."""
    d = re.sub(r"\D", "", text)
    if len(d) < 5:
        return None
    whole, dec = int(d[:3]), int(d[-2:])
    return whole + dec / 100 if 100 <= whole <= 130 and dec % 10 == 0 else None


def variants(im):
    g = im.convert("L")
    big = lambda s: g.resize((g.width * s, g.height * s))
    yield big(2)
    yield big(3)
    yield ImageOps.autocontrast(big(3))
    yield big(3).point(lambda p: 255 if p > 128 else 0)


def read_grade(im):
    for v in variants(im):
        for psm in (7, 6):
            t = pytesseract.image_to_string(v, config=f"--psm {psm} {CONFIG}")
            lines = t.strip().split("\n")
            line = lines[0] if psm == 7 else max(
                t.split("\n"), key=lambda s: len(re.sub(r"\D", "", s)), default="")
            val = parse(line)
            if val is not None:
                return val
    return None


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
