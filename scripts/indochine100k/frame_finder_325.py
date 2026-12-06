#!/usr/bin/env python3
"""1st edition (series 325): find the four corners of the printed map frame from the picture alone.
The frame is a group of parallel lines (heavy outer rule, then thin lines); the map frame is the innermost line of that group.
Rule and bars: docs/research/place-61-325.md ('Frame corners: automatic finder'). Half-size picture pixels.

    python3 frame_finder_325.py dev     # score on the development sheets only
    python3 frame_finder_325.py test    # score on the test sheets (only after the finder is frozen and committed)"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve()
W = HERE.parents[2] / "work/indochine-100k/place-61-325"
BAND = 0.30          # look for a side's frame in this outer share of the picture
GAP = 60             # px: lines closer than this belong to one frame group
REL = 0.35           # a line peak must reach this share of the band's strongest row


HEAVY = 0.4         # share of ink that marks the heavy outer rule
RUN = 4             # ... over at least this many rows (a plain edge line is 1-2 rows)
INNER = (60, 105)   # px inward from the heavy rule to the map frame line (printed standard, about 83 px at half size)


def ink(d):
    return d > 0.5 * np.percentile(d, 99.5)


def profile(a2, which, a, b, lo, hi):
    """Mean of a2 along the side, rows/cols lo..hi from that edge (index 0 = outermost), over the stretch a..b."""
    h, w = a2.shape
    if which == "top":
        return a2[lo:hi, a:b].mean(1)
    if which == "bottom":
        return a2[h - hi:h - lo, a:b].mean(1)[::-1]
    if which == "left":
        return a2[a:b, lo:hi].mean(0)
    return a2[a:b, w - hi:w - lo].mean(0)[::-1]


def to_xy(which, i, shape):
    h, w = shape
    return {"top": i, "left": i, "bottom": h - 1 - i, "right": w - 1 - i}[which]


def edge_of(m, i):
    """Move from a line's peak to its inner edge."""
    top = m[i]
    j = i
    while j + 1 < len(m) and j - i < 4 and m[j + 1] >= 0.5 * top:      # a frame line is 1-4 px thick
        j += 1
    i = j
    return i


def start_of_drawing(m):
    """First depth where the darkness rises from the paper level and stays up (10 px running minimum)."""
    paper = np.median(m[:30])
    inner = np.median(m[len(m) // 2:])
    thr = paper + 0.5 * (inner - paper)
    if inner - paper < 2:
        return None
    for i in range(len(m) - 10):
        if m[i:i + 10].min() >= thr:
            return i
    return None


def frame_depth(f, m, plain=False):
    """f: ink share, m: mean darkness, both from the edge inward. Depth of the map frame line's inner edge.
    plain: the side where a half sheet joins its other half (no frame rule there): the drawing's start."""
    if plain:
        return start_of_drawing(m)
    run, heavy = 0, None
    for i, v in enumerate(f):                          # heavy rule: the outermost run of RUN rows that are mostly ink
        run = run + 1 if v >= HEAVY else 0
        if run >= RUN:
            heavy = i - RUN + 1
            break
    if heavy is not None:
        a, b = heavy + INNER[0], min(len(m), heavy + INNER[1])
        if b <= a:
            return None
        return edge_of(m, a + int(np.argmax(m[a:b])))
    return start_of_drawing(m)


def find(path, half=None):
    im = np.asarray(Image.open(path).convert("L"), float)
    d = np.clip(np.median(im) - im, 0, None)
    k = ink(d).astype(float)
    h, w = k.shape
    glob = {}
    for s in ("top", "bottom", "left", "right"):
        along = w if s in ("top", "bottom") else h
        depth = int(BAND * (h if s in ("top", "bottom") else w))
        a, b = int(.2 * along), int(.8 * along)
        plain = (half == "W" and s == "right") or (half == "E" and s == "left")
        i = frame_depth(profile(k, s, a, b, 0, depth), profile(d, s, a, b, 0, depth), plain)
        if i is None:
            return None
        glob[s] = i

    def local(s, a, b):
        if (half == "W" and s == "right") or (half == "E" and s == "left"):
            return to_xy(s, glob[s], (h, w))
        along = w if s in ("top", "bottom") else h
        a, b = max(0, int(a)), min(along, int(b))
        g = glob[s]
        lo = max(0, g - 15)
        m = profile(d, s, a, b, lo, g + 16)
        return to_xy(s, lo + edge_of(m, int(np.argmax(m))), (h, w))
    T, B = to_xy("top", glob["top"], (h, w)), to_xy("bottom", glob["bottom"], (h, w))
    Lx, R = to_xy("left", glob["left"], (h, w)), to_xy("right", glob["right"], (h, w))
    n = 600
    out = {"top left": [local("left", T + 60, T + 60 + n), local("top", Lx + 60, Lx + 60 + n)],
           "top right": [local("right", T + 60, T + 60 + n), local("top", R - 60 - n, R - 60)],
           "bottom right": [local("right", B - 60 - n, B - 60), local("bottom", R - 60 - n, R - 60)],
           "bottom left": [local("left", B - 60 - n, B - 60), local("bottom", Lx + 60, Lx + 60 + n)]}
    return {c: [float(v[0]), float(v[1])] for c, v in out.items()}


HALF = {o["id"]: o["half"] for o in json.loads((W / "list.json").read_text())}


def score(ids):
    P = json.loads((W / "points.json").read_text())["sheets"]
    errs, sheets_ok, rows = [], 0, []
    for sid in ids:
        truth = P[sid].get("frame", {})
        if len(truth) < 4:
            continue
        f = find(W / "pictures" / f"{sid}.jpg", HALF[sid])
        e = [float(np.hypot(*(np.array(f[k]) - truth[k]))) if f else 999.0 for k in truth]
        errs += e
        sheets_ok += all(v <= 50 for v in e)
        rows.append((P[sid]["name"], [round(v) for v in e]))
    errs = np.array(errs)
    for r in rows:
        print(*r)
    n = len(rows)
    print(f"sheets {n}; corners {len(errs)}; median {np.median(errs):.1f} px; p90 {np.percentile(errs, 90):.1f} px; "
          f"sheets with all 4 within 50 px: {sheets_ok} of {n} ({100 * sheets_ok / max(n, 1):.0f}%)")
    return dict(sheets=n, median=float(np.median(errs)), p90=float(np.percentile(errs, 90)), all4_50=sheets_ok, rows=rows)


if __name__ == "__main__":
    dev = json.loads((W / "corner-dev.json").read_text())
    if sys.argv[1] == "dev":
        score(dev)
    elif sys.argv[1] == "test":  # run once; bars in docs/research/place-61-325.md
        r = score(json.loads((W / "corner-test.json").read_text()))
        r["pass"] = bool(r["median"] <= 8 and r["p90"] <= 30 and r["all4_50"] >= 0.9 * r["sheets"])
        (W / "corner-test-score.json").write_text(json.dumps(r, indent=1, ensure_ascii=False))
        print("PASS" if r["pass"] else "FAIL")
