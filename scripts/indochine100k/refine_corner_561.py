"""Series 561: refine each detected frame corner locally (edge-finder-561.md, round 2).

Run from the main checkout root:
  VMA_TILES_R2=1 work/ocr/.venv/bin/python <this> fetch <draw json> [...]   -> work/indochine-100k/corner-refine-561/<sheet>_<c>.png
  python3 <this> dev                       -> scores the stored and refined corners on round-1 clicks (development only)
  python3 <this> freeze <draw json>        -> work/indochine-100k/corner-refined-561.json for the sheets of that draw

For each corner, a 600 px window centred on the stored corner is read. Within it:
1. Candidate frame lines. A darkness profile runs across the window, averaged over a strip that starts 30 px and ends
   230 px inward of the stored corner. This is done for the horizontal and for the vertical line. Peaks are candidates.
2. Choose by colour. The true inner frame line borders the map's colour; the margin bands are plain paper. Colour is
   measured as chroma distance from the paper (Lab a, b; black ink has none). A candidate's score is the colour just
   inside it minus the colour just outside it. The best candidate is taken when its score passes COLOUR_MIN. Otherwise
   the candidate nearest the stored line is taken.
3. Line centre. Each chosen line's centre is the darkness-weighted mean within +-3 px of the peak. The corner is the
   crossing of the two lines."""
import json, os, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve()
TRACKED = HERE.parents[2] / "work/indochine-100k"
SHEETS = Path("work/indochine-100k")
WIN = SHEETS / "corner-refine-561"
OUT = TRACKED / "corner-refined-561.json"
S, NEAR, FAR, BAND, COLOUR_MIN, SEARCH, STRONG, COLOUR_GAP = 600, 30, 230, 10, 3.0, 60, 0.5, 3.0
INK, INK_L = float(os.environ.get("REFINE_INK", "15")), 60
JOINT = os.environ.get("REFINE_JOINT", "0") == "1"
INWARD = {"NW": (1, 1), "NE": (-1, 1), "SE": (-1, -1), "SW": (1, -1)}


def stored(sheet):
    return json.loads((SHEETS / f"{sheet}.json").read_text())["corners"]


def origin(x, y):
    return round(x) - S // 2, round(y) - S // 2


def fetch(draws):
    sys.path.insert(0, str(HERE.parents[2] / "work/ocr/scripts"))
    import socket
    import urllib3.util.connection as c
    c.allowed_gai_family = lambda: socket.AF_INET
    if not os.environ.get("VMA_TILES_R2"):
        sys.exit("set VMA_TILES_R2=1")
    import iiif_tiles as T
    WIN.mkdir(parents=True, exist_ok=True)
    sheets = sorted({s for d in draws for s in json.loads(Path(d).read_text())["sheet_json_sha256"]})
    for sid in sheets:
        info = T.get_image_info("https://iiif.maparchive.vn/iiif/" + sid)
        for c_, (x, y) in stored(sid).items():
            p = WIN / f"{sid}_{c_}.png"
            if p.exists():
                continue
            x0, y0 = origin(x, y)
            x0 = min(max(0, x0), info["width"] - S); y0 = min(max(0, y0), info["height"] - S)
            st = {}
            im = T.fetch_crop_level0("https://iiif.maparchive.vn/iiif/" + sid, x0, y0, S, S, S, stats=st, max_workers=6)
            if st.get("coverage", 0) < 1:
                print("incomplete", sid, c_); continue
            im.convert("RGB").save(p)
            (WIN / f"{sid}_{c_}.json").write_text(json.dumps([x0, y0]))
    print(len(sheets), "sheets fetched")


def lab_chroma(rgb):
    """sRGB (0-1) to CIE Lab, D65."""
    c = np.where(rgb > 0.04045, ((rgb + 0.055) / 1.055) ** 2.4, rgb / 12.92)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ M.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return 116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])


def refine_one(sid, c_):
    from PIL import Image
    p = WIN / f"{sid}_{c_}.png"
    x0, y0 = json.loads((WIN / f"{sid}_{c_}.json").read_text())
    rgb = np.asarray(Image.open(p).convert("RGB")) / 255.0
    L, A, B = lab_chroma(rgb)
    dark = 100 - L
    sx, sy = INWARD[c_]
    X, Y = stored(sid)[c_]
    cx, cy = X - x0, Y - y0
    # paper colour: the outward quadrant, away from lines
    ox = slice(0, max(1, int(cx) - 40)) if sx > 0 else slice(min(S - 1, int(cx) + 40), S)
    oy = slice(0, max(1, int(cy) - 40)) if sy > 0 else slice(min(S - 1, int(cy) + 40), S)
    pa, pb = np.median(A[oy, ox]), np.median(B[oy, ox])
    colour = np.hypot(A - pa, B - pb) + INK * (L < INK_L)  # content = tint or ink (hachures, line work); paper has neither

    CANDS, CENTRE = {}, {}

    def line(axis):
        # axis 'h': horizontal line, position along y; strip over x inward of the corner
        if axis == "h":
            a, b = sorted((int(cx + sx * NEAR), int(cx + sx * FAR))); a, b = max(a, 0), min(b, S)
            prof = dark[:, a:b].mean(1); col = colour[:, a:b].mean(1); c0, s_in = cy, sy
        else:
            a, b = sorted((int(cy + sy * NEAR), int(cy + sy * FAR))); a, b = max(a, 0), min(b, S)
            prof = dark[a:b, :].mean(0); col = colour[a:b, :].mean(0); c0, s_in = cx, sx
        base = np.median(prof)
        lo, hi = max(3, int(c0) - SEARCH), min(S - 3, int(c0) + SEARCH)
        cands = [i for i in range(lo, hi) if prof[i] >= prof[i - 1] and prof[i] >= prof[i + 1] and prof[i] - base > 8]
        if not cands:
            CANDS[axis] = []
            return c0, "none"
        top = max(prof[i] - base for i in cands)
        cands = [i for i in cands if prof[i] - base >= STRONG * top]  # frame lines are strong; map detail is faint
        def score(i):
            inn = col[i + s_in * 5: i + s_in * (5 + BAND): s_in] if s_in > 0 else col[i - 5 - BAND: i - 5]
            out = col[i - s_in * (5 + BAND): i - s_in * 5] if s_in > 0 else col[i + 5: i + 5 + BAND]
            return (inn.mean() if len(inn) else 0) - (out.mean() if len(out) else 0)
        sc = {i: score(i) for i in cands}
        if os.environ.get("REFINE_DEBUG"):
            print("   ", axis, {i: round(v, 1) for i, v in sc.items()})
        best = max(sc, key=sc.get)
        second = max([v for i, v in sc.items() if i != best], default=-1e9)
        if sc[best] >= COLOUR_MIN and sc[best] - second >= COLOUR_GAP:
            pick, why = best, "colour"
        else:
            pick, why = min(cands, key=lambda i: abs(i - c0)), "nearest"
        def centre(pk):
            w = np.arange(pk - 3, pk + 4)
            v = np.clip(prof[w] - base, 0, None)
            return float((w * v).sum() / v.sum()) if v.sum() > 0 else float(pk)
        CANDS[axis], CENTRE[axis] = cands, centre
        return centre(pick), why

    ry, wy = line("h"); rx, wx = line("v")
    if JOINT:
        hc, vc = CANDS.get("h", []), CANDS.get("v", [])
        def box(xa, xb, ya, yb):
            xa, xb = sorted((int(xa), int(xb))); ya, yb = sorted((int(ya), int(yb)))
            r = colour[max(ya, 0):min(yb, S), max(xa, 0):min(xb, S)]
            return float(r.mean()) if r.size else 0.0
        pairs = {}
        for h in hc:
            for v in vc:
                inn = box(v + sx * 4, v + sx * 30, h + sy * 4, h + sy * 30)
                out_h = box(v + sx * 4, v + sx * 30, h - sy * 4, h - sy * 30)   # beyond the horizontal line
                out_v = box(v - sx * 4, v - sx * 30, h + sy * 4, h + sy * 30)   # beyond the vertical line
                pairs[(h, v)] = inn - max(out_h, out_v)
        if pairs:
            ranked = sorted(pairs.items(), key=lambda kv: -kv[1])
            (bh, bv), b = ranked[0]
            gap = b - (ranked[1][1] if len(ranked) > 1 else -1e9)
            if b >= COLOUR_MIN and gap >= COLOUR_GAP:
                ry, rx = CENTRE["h"](bh), CENTRE["v"](bv)
                wx = wy = "joint"
    return [x0 + rx, y0 + ry], wx + "/" + wy


def dev():
    from statistics import median
    m = json.loads((TRACKED / "corner-clicks-561-draw.json").read_text())
    a = json.loads((TRACKED / "corner-clicks-561-answers.json").read_text())
    e_old, e_new, rows = [], [], []
    for w in m["windows"]:
        r = a[str(w["i"])]
        if w.get("repeat") or r["status"] != "click":
            continue
        cx, cy = w["x0"] + r["x"], w["y0"] + r["y"]
        X, Y = stored(w["sheet"])[w["corner"]]
        (nx, ny), why = refine_one(w["sheet"], w["corner"])
        eo, en = np.hypot(cx - X, cy - Y), np.hypot(cx - nx, cy - ny)
        e_old.append(eo); e_new.append(en); rows.append((w["sheet"][:8], w["corner"], round(eo, 1), round(en, 1), why))
    q = lambda v: sorted(v)[min(len(v) - 1, int(.9 * len(v)))]
    print(f"stored  median {median(e_old):.1f} p90 {q(e_old):.1f} max {max(e_old):.1f}")
    print(f"refined median {median(e_new):.1f} p90 {q(e_new):.1f} max {max(e_new):.1f}")
    for r in sorted(rows, key=lambda r: -r[3])[:12]:
        print(r)


def freeze(draw):
    sheets = sorted(json.loads(Path(draw).read_text())["sheet_json_sha256"])
    out = {sid: {c_: refine_one(sid, c_)[0] for c_ in INWARD} for sid in sheets}
    OUT.write_text(json.dumps(out, indent=1)); print(len(out), "sheets ->", OUT)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "fetch":
        fetch(sys.argv[2:])
    elif cmd == "dev":
        dev()
    elif cmd == "freeze":
        freeze(sys.argv[2])
