#!/usr/bin/env python3
"""Series 325: find the nested map frame on the work-scale overview, and place longitude label boxes from it.

Why: label_boxes / label_boxes_v2 trust res["border_candidates"], which sometimes hits the outer border and
sometimes the neat line. v2 hid that with a +-240 px box. This finds the frame lines itself, names each one,
and checks the result, so a box can be placed on the label band and a bad frame can be refused.

Frame, seen from the map outward (measured on 159 sheets, see tick-frame-325.md): neat line (0 mm), a graduation
band line (about 6.5 mm out), the outer border (12 to 17 mm out, a thick line, often with a thin one beside it).
The tick labels sit between the band line and the outer border.

Method (after Meijers & Schoonman 2024 and Gede & Varga 2021):
  1. per side, split the overview into strips along the side; in each strip take the 1D dark-pixel profile
     across the side and keep its peaks;
  2. fit straight lines to the peaks across strips (exhaustive pairs, then inliers, then refit), tilt up to 0.015;
  3. the neat line of a side is the line that has a band line and an outer line at the template offsets outward
     (offsets in millimetres of paper, from the scan scale);
  4. a missing side is looked for near the place the opposite side and the catalogue size predict;
  5. reject checks: all four sides found, size against the catalogue extent, aspect against the catalogue
     extent, opposite sides equal, diagonals equal.

Scan scale. Expected neat-line size in pixels = catalogue extent in metres x px_per_m. px_per_m is not one number
for all sheets (scan widths run 2,900 to 9,900 px), so it is taken per sheet as MEDIAN_NEAT_W_FRAC * image width /
catalogue width in metres, where MEDIAN_NEAT_W_FRAC is the median over the 159 'ok' sheets of neat width / image
width (`python frame325.py calibrate` recomputes it). It is a prior only; the measured frame sets the final scale.

Local only: reads the per-sheet JSON and the overview PNG in work/indochine-100k/325-graticule/. No network.

    python3 scripts/indochine100k/frame325.py calibrate
    python3 scripts/indochine100k/frame325.py run      # writes work/indochine-100k/frame325-results.json
"""
import json
import math
import os
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))

GRAT = Path(os.environ.get("GRAT325", "/Users/airm1/Work/Projects/vietnam-map-archive/work/indochine-100k/325-graticule"))
REPO = Path(__file__).resolve().parents[2]

MEDIAN_NEAT_W_FRAC = 0.877           # neat width / image width, median of the 159 'ok' sheets (calibrate)
PARIS_DEG = 2.33722917               # Paris meridian east of Greenwich, degrees
MID_MM = (4.5, 10.0)                  # band line, mm outward from the neat line
OUT_MM = (11.5, 20.0)                # outer border
LABEL_MM = 10.5                      # label centre, mm outward, when the band line or outer border is missing
TOL_SIZE = 0.08                      # measured neat size vs prior size
TOL_ASPECT = 0.02                    # measured W/H vs catalogue W/H
TOL_PARALLEL = 0.015                 # opposite sides, diagonals
BC_TOL_MM = 1.5                      # border_candidates vs a frame line
BOX_W, BOX_H = 400, 220              # v3 box, full-res px (v2 is 400 x 480)


# ---------- lines ----------

def dark_mask(im):
    bg = np.percentile(im, 90)
    return (bg - im) > 0.3 * (bg - np.percentile(im, 1))


def lines_on_axis(dk, nstrip=8, lo=0.12, hi=0.88, thr=0.45, tol=2.5, slope=0.015, minsup=5):
    """Lines running along axis 1 of dk. Returns [(pos at mid of axis 1, slope, strips supporting, mean strength)]."""
    H, W = dk.shape
    edges = np.linspace(lo * W, hi * W, nstrip + 1).astype(int)
    pts = []
    for s in range(nstrip):
        p = np.convolve(dk[:, edges[s]:edges[s + 1]].mean(1), [.25, .5, .25], "same")
        xc = (edges[s] + edges[s + 1]) / 2
        for y in range(1, H - 1):
            if p[y] >= thr and p[y] >= p[y - 1] and p[y] > p[y + 1]:
                pts.append((s, xc, y, p[y]))
    pts = np.array(pts) if pts else np.zeros((0, 4))
    out, used, xm = [], np.zeros(len(pts), bool), W / 2
    for _ in range(14):
        idx = np.where(~used)[0]
        best = None
        for a in idx:
            for b in idx:
                if pts[b, 0] <= pts[a, 0]:
                    continue
                m = (pts[b, 2] - pts[a, 2]) / (pts[b, 1] - pts[a, 1])
                if abs(m) > slope:
                    continue
                pred = pts[a, 2] + m * (xm - pts[a, 1]) + m * (pts[idx, 1] - xm)
                inl = idx[np.abs(pts[idx, 2] - pred) <= tol]
                n = len(set(pts[inl, 0]))
                score = n + 0.001 * len(inl)
                if best is None or score > best[0]:
                    best = (score, inl, n)
        if best is None or best[2] < minsup:
            break
        _, inl, n = best
        A = np.polyfit(pts[inl, 1] - xm, pts[inl, 2], 1)
        out.append((float(A[1]), float(A[0]), int(n), float(pts[inl, 3].mean())))
        used[inl] = True
    return sorted(out)


def frame_candidates(lines, outward, mm):
    """Every line that could be a neat line: it has a band line at MID_MM and/or an outer line at OUT_MM outward.
    outward = +1 if outward means larger pos, -1 if smaller; mm = overview px per mm of paper.
    Returns [dict(kind 'full'|'partial', neat, mid, outer, score)]."""
    out = []
    for n in lines:
        mids = [l for l in lines if MID_MM[0] <= outward * (l[0] - n[0]) / mm <= MID_MM[1]]
        outs = [l for l in lines if OUT_MM[0] <= outward * (l[0] - n[0]) / mm <= OUT_MM[1]]
        if not (mids or outs):
            continue
        mid = max(mids, key=lambda l: l[2]) if mids else None
        out_ = max(outs, key=lambda l: outward * l[0]) if outs else None      # the outermost
        kind = "full" if (mid and out_) else "partial"
        score = (20 if kind == "full" else 0) + n[2] + (mid[2] if mid else 0) + (out_[2] if out_ else 0)
        out.append(dict(kind=kind, neat=n, mid=mid, outer=out_, score=score))
    return out


def pick_pair(ca, cb, size, sign):
    """Best (a, b) with b.neat - a.neat = sign*size within TOL_SIZE. Returns (a, b) or None."""
    best = None
    for a in ca:
        for b in cb:
            dev = (sign * (b["neat"][0] - a["neat"][0])) / size - 1
            if abs(dev) > TOL_SIZE:
                continue
            sc = a["score"] + b["score"] - 20 * abs(dev)
            if best is None or sc > best[0]:
                best = (sc, a, b)
    return best[1:] if best else None


# ---------- sheet ----------

def sheet_geometry(res):
    b = res["box"]
    la = (b["north"] + b["south"]) / 2
    mw = (b["east"] - b["west"]) * 111320 * math.cos(math.radians(la))
    mh = (b["north"] - b["south"]) * 110574
    return mw, mh


def find_frame(res, im):
    """Frame of one sheet. Returns dict with 'pass', 'reason', side details, corners (full-res px)."""
    Hh, Ww = im.shape
    k = res["size"][0] / Ww                         # full px per overview px
    mw, mh = sheet_geometry(res)
    pxm = MEDIAN_NEAT_W_FRAC * res["size"][0] / mw  # prior, full px per metre of ground
    mm = pxm * 100 / k                              # overview px per mm of paper (1:100,000)
    dk = dark_mask(im)
    exp_w, exp_h = mw * pxm / k, mh * pxm / k       # expected neat size, overview px
    reasons = []

    band = {"T": dk[:int(.2 * Hh)], "B": dk[int(.8 * Hh):], "L": dk.T[:int(.2 * Ww)], "R": dk.T[int(.8 * Ww):]}
    off = {"T": 0, "B": int(.8 * Hh), "L": 0, "R": int(.8 * Ww)}
    outw = {"T": -1, "B": 1, "L": -1, "R": 1}
    side = {}
    for s in "TBLR":
        lines = [(p + off[s], m, n, st) for p, m, n, st in lines_on_axis(band[s])]
        side[s] = dict(found=None, lines=lines, cands=frame_candidates(lines, outw[s], mm))
    # joint choice of the four neat lines: the pattern scores, with size and aspect from the catalogue as constraints
    import itertools
    if all(side[x]["cands"] for x in "TBLR"):
        vs = [(a, b, a["score"] + b["score"], (b["neat"][0] - a["neat"][0]) / exp_h) for a in side["T"]["cands"] for b in side["B"]["cands"]]
        vs = [t for t in vs if abs(t[3] - 1) <= TOL_SIZE]
        hs = [(a, b, a["score"] + b["score"], (b["neat"][0] - a["neat"][0]) / exp_w) for a in side["L"]["cands"] for b in side["R"]["cands"]]
        hs = [t for t in hs if abs(t[3] - 1) <= TOL_SIZE]
        best = None
        for cT, cB, sv, rh in vs:
            for cL, cR, sh, rw in hs:
                da = rw / rh - 1 - ((mw / mh) / (exp_w / exp_h) - 1)
                if abs(da) > TOL_ASPECT:
                    continue
                sc = sv + sh - 1500 * abs(da)
                if best is None or sc > best[0]:
                    best = (sc, cT, cB, cL, cR)
        if best:
            for x, c in zip("TBLR", best[1:]):
                side[x]["found"] = c
    if not all(side[x]["found"] for x in "TBLR"):      # no consistent four: best candidate per side, the checks will say why
        for x in "TBLR":
            if side[x]["found"] is None and side[x]["cands"]:
                side[x]["found"] = max(side[x]["cands"], key=lambda c: c["score"])
    # a missing side: look near the prediction from the opposite side and the expected size
    for s, o, size in (("T", "B", exp_h), ("B", "T", exp_h), ("L", "R", exp_w), ("R", "L", exp_w)):
        if side[s]["found"] or not side[o]["found"]:
            continue
        pred = side[o]["found"]["neat"][0] + (size if s in "BR" else -size)
        near = [l for l in side[s]["lines"] if abs(l[0] - pred) <= TOL_SIZE * size and l[2] >= 5]
        if near:
            n = min(near, key=lambda l: abs(l[0] - pred))
            side[s]["found"] = dict(kind="recovered", neat=n, mid=None, outer=None)
        else:
            side[s]["found"] = dict(kind="predicted", neat=(pred, 0.0, 0, 0.0), mid=None, outer=None)
    for s in "TBLR":
        if side[s]["found"] is None:
            return {"pass": False, "reason": "no frame on side " + s, "reasons": ["no frame on side " + s], "kinds": {}}
    kinds = {s: side[s]["found"]["kind"] for s in "TBLR"}
    for s in "TBLR":
        if kinds[s] == "predicted":
            reasons.append(f"side {s}: no line near the predicted place")
        elif kinds[s] == "partial":
            reasons.append(f"side {s}: band line or outer border missing")
    def line_xy_h(l, x):      # horizontal line: y at x
        return l[0] + l[1] * (x - Ww / 2)

    def line_xy_v(l, y):      # vertical line: x at y
        return l[0] + l[1] * (y - Hh / 2)

    Tn, Bn, Ln, Rn = (side[s]["found"]["neat"] for s in "TBLR")
    corners = {}
    for cn, h, v in (("NW", Tn, Ln), ("NE", Tn, Rn), ("SW", Bn, Ln), ("SE", Bn, Rn)):
        x = v[0]
        for _ in range(3):
            y = line_xy_h(h, x)
            x = line_xy_v(v, y)
        corners[cn] = (x, line_xy_h(h, x))
    d = lambda a, b: math.hypot(corners[a][0] - corners[b][0], corners[a][1] - corners[b][1])
    wt, wb, hl, hr = d("NW", "NE"), d("SW", "SE"), d("NW", "SW"), d("NE", "SE")
    dg1, dg2 = d("NW", "SE"), d("NE", "SW")
    W_, H_ = (wt + wb) / 2, (hl + hr) / 2
    checks = dict(
        size_w=W_ / exp_w - 1, size_h=H_ / exp_h - 1,
        aspect=(W_ / H_) / (mw / mh) - 1,
        top_vs_bottom=wt / wb - 1, left_vs_right=hl / hr - 1, diagonals=dg1 / dg2 - 1)
    if abs(checks["size_w"]) > TOL_SIZE or abs(checks["size_h"]) > TOL_SIZE:
        reasons.append("size differs from the catalogue extent")
    if abs(checks["aspect"]) > TOL_ASPECT:
        reasons.append("aspect differs from the catalogue extent")
    if abs(checks["top_vs_bottom"]) > TOL_PARALLEL or abs(checks["left_vs_right"]) > TOL_PARALLEL:
        reasons.append("opposite sides unequal")
    if abs(checks["diagonals"]) > TOL_PARALLEL:
        reasons.append("diagonals unequal")
    # cross-check with the older detector: border_candidates must sit on one of this side's frame lines
    bc = res["border_candidates"]
    which = {}
    for sd in "TBLR":
        f = side[sd]["found"]
        pos = bc[sd] * res["scale"] / k
        hit = [q for q in ("neat", "mid", "outer") if f[q] and abs(f[q][0] - pos) <= BC_TOL_MM * mm]
        which[sd] = hit[0] if hit else None
        if not hit:
            reasons.append(f"side {sd}: border_candidates matches none of the frame lines")
    full = lambda p: [p[0] * k, p[1] * k]
    return {"pass": not reasons, "pass_without_bc_check": not [r for r in reasons if "border_candidates" not in r], "reason": "; ".join(reasons) or "ok", "reasons": reasons, "kinds": kinds, "bc_is": which,
            "checks": {a: round(b, 4) for a, b in checks.items()},
            "corners": {c: full(p) for c, p in corners.items()},
            "k": k, "mm_overview_px": mm,
            "label_y": {s: _label_y(side[s]["found"], outw[s], mm, k) for s in "TB"},
            "side_lines": {s: {q: (list(map(float, side[s]["found"][q])) if side[s]["found"][q] else None)
                               for q in ("neat", "mid", "outer")} | {"kind": kinds[s]} for s in "TBLR"}}


def _label_y(f, outward, mm, k):
    """Label band centre as an offset in full px outward from the neat line (always positive)."""
    n = f["neat"][0]
    if f["mid"] and f["outer"]:
        return abs(((f["mid"][0] + f["outer"][0]) / 2 - n)) * k
    return LABEL_MM * mm * k


def load_sheet(u):
    return json.loads((GRAT / f"{u}.json").read_text()), np.array(Image.open(GRAT / f"{u}.png").convert("L")).astype(float)


def grade_to_lon(g):
    return g * 0.9 + PARIS_DEG


def label_boxes_v3(res, frame=None, im=None):
    """Longitude label boxes from the found frame. Returns (boxes, info). boxes has the same shape as
    label_boxes_v2's output for lon names: {name: [("top", box), ("bottom", box)]}; sheets whose frame is
    rejected, or ticks outside the catalogue extent, fall back to label_boxes_v2 (info['used'] says which)."""
    from indochine325_labels import label_boxes_v2
    v2 = label_boxes_v2(res)
    if frame is None:
        if im is None:
            _, im = load_sheet(res["id"])
        frame = find_frame(res, im)
    out, used = {}, {}
    b = res["box"]
    c = frame.get("corners")
    for name, sides in v2.items():
        if not name.startswith("lon"):
            out[name] = sides
            continue
        if not frame["pass"] or not c:
            out[name], used[name] = sides, "v2 (frame rejected)"
            continue
        t = (grade_to_lon(float(name[3:])) - b["west"]) / (b["east"] - b["west"])
        if not -0.02 <= t <= 1.02:
            out[name], used[name] = sides, "v2 (tick outside catalogue extent)"
            continue
        lab = {}
        for side, (a, z), key in (("top", ("NW", "NE"), "T"), ("bottom", ("SW", "SE"), "B")):
            x = c[a][0] + t * (c[z][0] - c[a][0])
            ytick = c[a][1] + t * (c[z][1] - c[a][1])
            y = ytick - frame["label_y"][key] if key == "T" else ytick + frame["label_y"][key]
            lab[side] = (side, (x - BOX_W / 2, y - BOX_H / 2, x + BOX_W / 2, y + BOX_H / 2))
        out[name] = [lab["top"], lab["bottom"]]
        used[name] = "v3"
    return out, used


def sheet_ids():
    return sorted(p.stem for p in GRAT.glob("*.json") if re.fullmatch(r"[0-9a-f-]{36}", p.stem))


def calibrate():
    fr = []
    for u in sheet_ids():
        r = json.loads((GRAT / f"{u}.json").read_text())
        if r["status"] != "ok":
            continue
        c, s = r["corners"], r["scale"]
        w = (c["NE"]["px"][0] - c["NW"]["px"][0] + c["SE"]["px"][0] - c["SW"]["px"][0]) / 2 * s
        fr.append(w / r["size"][0])
    print(len(fr), "ok sheets; median neat width / image width =", round(float(np.median(fr)), 4))


def run():
    rows = {}
    for u in sheet_ids():
        r, im = load_sheet(u)
        if "border_candidates" not in r or "box" not in r:
            rows[u] = {"pass": False, "reason": "no border_candidates in the sheet JSON"}
            continue
        rows[u] = find_frame(r, im)
    out = REPO / "work/indochine-100k/frame325-results.json"
    out.write_text(json.dumps(rows, indent=1, default=float))
    print(len(rows), "sheets;", sum(v["pass"] for v in rows.values()), "pass ->", out)


if __name__ == "__main__":
    {"calibrate": calibrate, "run": run}[sys.argv[1]]()
