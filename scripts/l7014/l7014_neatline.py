#!/usr/bin/env python3
"""Find a sheet's printed neatline corners in its own pixels.

The neatline is the one line on the sheet with paper margin on one side and map
content on the other. Everything further in -- grid lines, boundaries, the inner
rule some editions print -- has map on both sides, which is what separates them.

So: classify paper, walk inward from each side until it stops being paper and
stays stopped, fit a straight line through those crossings, and intersect
adjacent lines for the corners. Fitting is what makes it work. Marginal text, a
torn edge and a stray tick move individual rows; they cannot move a line fitted
through hundreds of them with the outliers trimmed.

    python3 scripts/l7014/l7014_neatline.py validate     # against the GeoPDFs' own NEATLINE
    python3 scripts/l7014/l7014_neatline.py propose      # -> work/l7014/gcp/<sheet>.proposed.json

Validate first, always. This proposes; a person accepts.
"""

import json
import math
import re
import sys
from pathlib import Path

import numpy as np
from osgeo import gdal

gdal.UseExceptions()
gdal.PushErrorHandler("CPLQuietErrorHandler")

WORK = Path("work/l7014")
WIDE = 1400            # working width; the refine pass goes back to full scale
RUN = 0.020            # a crossing must stay non-paper for this much of the width
SPAN = (0.12, 0.88)    # sample this part of each edge, away from the corners
INSIDE = 0.55          # a crossing needs the window this much "map"
MARGIN = 0.50          # ...and no more than this much blank paper
TRIM = 3.0             # outlier trim, in median absolute residuals

# The gate an edge has to clear to be proposed at all. Measured over 232 edges
# on 60 GeoPDFs against their own NEATLINE: it accepts 46% of edges and every
# single one it accepts is right — median 1.7 px, p95 6.8, worst 10.1. It is
# deliberately lopsided. A rejected good edge costs four clicks; an accepted bad
# one costs a sheet placed hundreds of metres out with nothing to show for it.
GATE = {"residual": 2.0, "inliers": 0.55, "found": 0.60}


def read_scaled(path, width=WIDE):
    ds = gdal.Open(str(path))
    W, H = ds.RasterXSize, ds.RasterYSize
    h = max(1, round(H * width / W))
    small = gdal.Translate("", ds, format="MEM", width=width, height=h,
                           bandList=[1, 2, 3], resampleAlg="average")
    return np.asarray(small.ReadAsArray(), dtype=float).transpose(1, 2, 0), W, H


def paper_mask(img):
    """Paper is the bright, unsaturated colour the margin is made of."""
    h, w, _ = img.shape
    ring = np.concatenate([
        img[: int(h * 0.02)].reshape(-1, 3), img[-int(h * 0.02):].reshape(-1, 3),
        img[:, : int(w * 0.02)].reshape(-1, 3), img[:, -int(w * 0.02):].reshape(-1, 3),
    ])
    ring = ring[ring.min(axis=1) > 150]
    if len(ring) < 100:
        return None
    base = np.median(ring, axis=0)
    # Generous on brightness, tight on hue: a pale field inside the map is still
    # map, and the margin can be shadowed at the edge of the scan.
    d = np.abs(img - base).max(axis=2)
    return (d < 34) & (img.min(axis=2) > 165)


def colour_mask(img):
    """Where the sheet is printed in colour rather than in ink on white.

    This is the discriminator the margins need. The title block above the top
    neatline and the legend below the bottom one are black text on white paper —
    neutral, no hue. The map body is tinted: green vegetation, blue water, brown
    contours. So "the first place that stops being paper" finds the title block,
    but "the first place that starts being coloured" finds the map.
    """
    mx = img.max(axis=2)
    mn = img.min(axis=2)
    return (mx - mn > 14) & (mx > 60)


def crossings(paper, inside, side):
    """Where the margin gives way to the map, per row (or column) of one side.

    `inside` is whatever says "this is map and not margin" — hue for a coloured
    sheet, texture for a pale one. Both share this walk, and both face the same
    gate afterwards.
    """
    flip = {"L": lambda a: a, "R": lambda a: a[:, ::-1],
            "T": lambda a: a.T,  "B": lambda a: a.T[:, ::-1]}[side]
    P, C = flip(paper), flip(inside)
    span, n = P.shape
    win = max(10, int(0.030 * n))
    limit = int(n * 0.32)
    out = []
    for i in range(int(span * SPAN[0]), int(span * SPAN[1])):
        prow, crow = P[i], C[i]
        for j in range(int(n * 0.004), limit - win):
            # Both anchors, or the crossing slides. It must be the first pixel
            # that is map — otherwise the window merely averaging out as map
            # fires half a window early, a clean 73 px bias on every sheet — and
            # the first that is not margin, because a sheet with a tinted margin
            # reads as "map" from x=0 and the hue anchor alone means nothing.
            if not crow[j] or prow[j]:
                continue
            w = slice(j, j + win)
            # "Mostly map from here on", not "no paper from here on". The delta
            # sheets are half blank paper *inside* the neatline — pale water and
            # paddy — so demanding the absence of paper meant the crossing could
            # never fire on exactly the sheets that needed it most.
            if crow[w].mean() > INSIDE and prow[w].mean() < MARGIN:
                out.append((i, j))
                break
    return out


def busy_mask(img):
    """Where the sheet carries printing, as opposed to being blank paper.

    Brightness and colour both fail on the delta sheets — Can Gio, Go Cong,
    Binh Dai — whose map body is pale water and paddy, as white and as neutral
    as the margin beside it. What the margin does not have is *texture*: outside
    the neatline the paper is blank, and inside it there is always linework,
    stipple or a name. Local variance sees that where a threshold on the pixel
    value cannot.
    """
    g = img.mean(axis=2)
    k = 5
    pad = np.pad(g, k, mode="edge")
    c1 = pad.cumsum(0).cumsum(1)
    c2 = (pad * pad).cumsum(0).cumsum(1)

    def box(c):
        h, w = g.shape
        n = 2 * k
        return (c[n:h + n, n:w + n] - c[0:h, n:w + n]
                - c[n:h + n, 0:w] + c[0:h, 0:w]) / (n * n)

    var = np.maximum(box(c2) - box(c1) ** 2, 0)
    sd = np.sqrt(var)
    # The margin's own quiet, measured on this scan rather than assumed: scans
    # differ in noise by more than the threshold does.
    h, w = sd.shape
    quiet = np.concatenate([sd[: int(h * .015)].ravel(), sd[-int(h * .015):].ravel(),
                            sd[:, : int(w * .015)].ravel(), sd[:, -int(w * .015):].ravel()])
    return sd > max(3.0, float(np.percentile(quiet, 97)) * 1.6)


def fit(points):
    """Least squares with the outliers trimmed away — the part that matters."""
    if len(points) < 40:
        return None
    a = np.array([p[0] for p in points], float)
    b = np.array([p[1] for p in points], float)
    keep = np.ones(len(a), bool)
    for _ in range(8):
        m, c = np.polyfit(a[keep], b[keep], 1)
        r = np.abs(b - (m * a + c))
        med = np.median(r[keep]) or 1.0
        new = r < max(1.5, TRIM * med)
        if new.sum() < 30 or (new == keep).all():
            keep = new
            break
        keep = new
    m, c = np.polyfit(a[keep], b[keep], 1)
    return m, c, float(np.median(np.abs(b[keep] - (m * a[keep] + c)))), int(keep.sum())


def corners(path, expect=None, gate=None, centre=False):
    """`centre=True` moves each corner from the finder's edge reading to the centre
    of the printed frame line (see refine_centre); the default leaves the old
    output exactly as it was, and the old corner is kept as "px_edge".

    `gate` overrides the module GATE for this call only -- e.g. to test a
    looser threshold against a population `validate` has no ground truth for
    (see scripts/l7014/l7014_autoplace.py). Never changes what `validate`/`propose`
    do by default."""
    gate = gate or GATE
    img, W, H = read_scaled(path)
    mask = paper_mask(img)
    if mask is None:
        return None
    h, w, _ = img.shape
    colour = colour_mask(img)
    busy = busy_mask(img)
    lines = {}
    for side in "LRTB":
        span = h if side in "LR" else w
        sampled = max(1, int(span * SPAN[1]) - int(span * SPAN[0]))
        best = None
        # Two independent readings of the same line. Either may be the one that
        # works on a given sheet; both face the same gate, so taking whichever
        # scores higher cannot let a bad edge through.
        for pts in (crossings(mask, colour, side), crossings(mask, busy, side)):
            f = fit(pts)
            if not f:
                continue
            m, c, res, n = f
            ok = (res < gate["residual"] and n / sampled > gate["inliers"]
                  and len(pts) / sampled > gate["found"])
            score = (ok, n / sampled - res / 10)
            if best is None or score > best[0]:
                best = (score, m, c, res, n, len(pts), ok)
        if best is None:
            return None
        _, m, c, res, n, found, ok = best
        if side == "R":   m, c = -m, w - 1 - c
        elif side == "B": m, c = -m, h - 1 - c
        lines[side] = {"m": m, "c": c, "res": res,
                       "inliers": n / sampled, "found": found / sampled, "ok": ok}

    def cross(vert, horiz):
        v, hz = lines[vert], lines[horiz]
        y = (hz["m"] * v["c"] + hz["c"]) / (1 - hz["m"] * v["m"])
        return (v["m"] * y + v["c"], y)

    sc = W / w
    out = {}
    for k, (a, b) in (("NW", ("L", "T")), ("NE", ("R", "T")),
                      ("SE", ("R", "B")), ("SW", ("L", "B"))):
        x, y = cross(a, b)
        out[k] = {"px": [x * sc, y * sc], "ok": lines[a]["ok"] and lines[b]["ok"],
                  "edges": [a, b]}
    good, why = quad_ok(out, expect)
    if not good:
        # A failed quad means at least one edge is wrong, and nothing here says
        # which — so no corner can be proposed. The edges keep their own verdict:
        # each was gated on its own evidence, and a guide line is checkable in a
        # way a control point is not. It either lies along the printed neatline
        # on screen or it visibly does not.
        for v in out.values():
            v["ok"] = False
    full = {k: {"m": v["m"], "c": v["c"] * sc, "ok": v["ok"],
                "res": v["res"], "inliers": v["inliers"], "found": v["found"]}
            for k, v in lines.items()}
    if centre:
        refine_centre(path, out, full)
    return out, full, W, H, (good, why)


# --- line-centre refinement -------------------------------------------------
# The crossing walk above stops at the first pixel that is not margin, i.e. at the
# outer or inner edge of the printed line, not at its middle. The printed frame
# line is 2-5 px wide at full scale, so the corner can sit a few pixels off the
# centre of the line, the same way on every corner. Same method as the 1:100k
# refine (scripts/indochine100k/refine_corner_561.py, step 3): the line's centre
# is the darkness-weighted mean within +-CENTRE_HALF px of the profile peak; the
# corner is the crossing of the two centred lines.
CENTRE_NEAR, CENTRE_FAR = 30, 230   # strip along the line, px inward of the corner
CENTRE_REACH = 12                   # profile half-width across the line, px
CENTRE_PICK = 8                     # the line must lie this near the finder's own
CENTRE_HALF = 3
CENTRE_MIN = 8.0                    # prominence, grey levels, for a peak to count
CENTRE_STRONG = 0.5                 # of the strongest peak, to leave out map detail
INWARD = {"NW": (1, 1), "NE": (-1, 1), "SE": (-1, -1), "SW": (1, -1)}


def _line_profile(A, ox, oy, m, c, vertical, along):
    """Darkness across a line, averaged over `along` (positions along the line).
    The line is x = m*y + c (vertical) or y = m*x + c (horizontal), in sheet
    pixels; (ox, oy) is the window origin. Rows are sheared to follow the slope.
    Returns the profile at offsets -REACH..REACH from the finder's line."""
    offs = np.arange(-CENTRE_REACH, CENTRE_REACH + 1)
    Ah = A if vertical else A.T            # rows run along the line either way
    o_across, o_along = (ox, oy) if vertical else (oy, ox)
    acc = np.zeros(len(offs)); n = 0
    for t in along:
        r = int(t) - o_along
        if not 0 <= r < Ah.shape[0]:
            continue
        pos = m * t + c - o_across + offs
        i0 = np.floor(pos).astype(int); fr = pos - i0
        if i0.min() < 0 or i0.max() + 1 >= Ah.shape[1]:
            continue
        acc += Ah[r, i0] * (1 - fr) + Ah[r, i0 + 1] * fr; n += 1
    return (acc / n if n >= 40 else None), offs


def _line_centre(prof, offs):
    """Offset of the printed line's centre from the finder's line, or None.
    Candidate = a peak with prominence over both shoulders; the one nearest the
    finder's line is taken (the finder locked onto the outermost line, so a thin
    inner neatline lies further in and is passed over). The centre is the
    darkness-weighted mean within +-CENTRE_HALF of the peak, weighted by the
    excess over the higher shoulder, so a tinted field beside the line adds
    nothing."""
    k = CENTRE_REACH
    cands = []
    for i in range(6, len(prof) - 6):
        if prof[i] >= prof[i - 1] and prof[i] >= prof[i + 1]:
            prom = prof[i] - max(prof[i - 5], prof[i + 5])
            if prom > CENTRE_MIN:
                cands.append((i, prom))
    if not cands:
        return None
    top = max(p for _, p in cands)
    cands = [i for i, p in cands if p >= CENTRE_STRONG * top and abs(offs[i]) <= CENTRE_PICK]
    if not cands:
        return None
    i = min(cands, key=lambda j: abs(offs[j]))
    # a flat-topped line: take the middle of the run within 15% of the peak
    lo, hi = i, i
    lim = prof[i] - 0.15 * (prof[i] - min(prof[i - 5], prof[i + 5]))
    while lo > 0 and prof[lo - 1] >= lim: lo -= 1
    while hi < len(prof) - 1 and prof[hi + 1] >= lim: hi += 1
    mid = (lo + hi) / 2
    base = max(prof[max(0, int(round(mid)) - 6)], prof[min(len(prof) - 1, int(round(mid)) + 6)])
    w = np.arange(int(round(mid)) - CENTRE_HALF, int(round(mid)) + CENTRE_HALF + 1)
    w = w[(w >= 0) & (w < len(prof))]
    v = np.clip(prof[w] - base, 0, None)
    if v.sum() <= 0:
        return None
    return float((offs[w] * v).sum() / v.sum())


def refine_centre(path, out, lines):
    """Move each corner in `out` to the crossing of its two lines' centres.
    Keeps the edge reading as "px_edge"; "centred" says which lines were found
    (a line not found keeps the finder's own position for that line)."""
    ds = gdal.Open(str(path))
    W, H = ds.RasterXSize, ds.RasterYSize
    for k, cr in out.items():
        sx, sy = INWARD[k]
        x, y = cr["px"]
        if not (0 <= x < W and 0 <= y < H):   # an edge that left the raster: nothing to centre
            cr["px_edge"] = list(cr["px"]); cr["centred"] = {e: False for e in cr["edges"]}
            continue
        pad = CENTRE_FAR + CENTRE_REACH + 40
        ox, oy = max(0, int(x) - pad), max(0, int(y) - pad)
        w, h = min(W, int(x) + pad) - ox, min(H, int(y) + pad) - oy
        a = ds.ReadAsArray(ox, oy, w, h).astype(float)
        A = 255 - (a[:3].mean(0) if a.ndim == 3 else a)
        found, newl = {}, {}
        for side in cr["edges"]:
            L = lines[side]
            vertical = side in "LR"
            if vertical:
                a0, a1 = sorted((y + sy * CENTRE_NEAR, y + sy * CENTRE_FAR))
            else:
                a0, a1 = sorted((x + sx * CENTRE_NEAR, x + sx * CENTRE_FAR))
            along = np.arange(max(0, int(a0)), int(a1))
            prof, offs = _line_profile(A, ox, oy, L["m"], L["c"], vertical, along)
            d = _line_centre(prof, offs) if prof is not None else None
            found[side] = d is not None
            # edge convention (pixel i spans [i, i+1)), as the finder and the GeoPDF use
            c2 = L["c"] + (d if d is not None else 0.0) + (0.5 if d is not None else 0.0)
            newl[side] = (L["m"], c2)
        (vm, vc), (hm, hc) = newl[cr["edges"][0]], newl[cr["edges"][1]]
        yy = (hm * vc + hc) / (1 - hm * vm)
        cr["px_edge"] = list(cr["px"])
        cr["px"] = [vm * yy + vc, yy]
        cr["centred"] = found
    return out


# --- whole-edge frame finder -------------------------------------------------
# docs/research/l7014-edge-fresh.md. The corner finders above read the frame near a corner. This one reads the
# whole side: a cross-profile every FE_STEP px along each side, the printed line's darkness-weighted centre in
# each profile, a robust straight line through all the centres, and the corner as the crossing of two such
# lines. It refuses, rather than guesses, when a side or the frame fails a check. Thresholds below are set from
# first principles and from the GeoPDF NEATLINE geometry of the 50 sheets already used (frame height and aspect,
# side parallelism), never from anyone's answers, and are frozen with the commit that adds them.
FE_DPI = 300                # the PDFs hold 300 ppi images; every sheet is rendered at this (m/px = 0.0254/300*50000)
FE_STEP = 20                # px between profiles along a side
FE_STRIP = 12               # px averaged along the line in one profile
FE_END = 80                 # px left out at each end of a side (the crossing frame line, corner ticks)
FE_REACH = 40               # profile half-width across the line, px
FE_PICK = (30, 10, 10)      # the line must lie this near the seed line, per pass (3 passes; seed = old finder, then each fit)
FE_SHOULDER = 8             # px; a peak's prominence is over the higher of the two shoulders this far out
FE_HALF = 4                 # px; the centre is the darkness-weighted mean within +-FE_HALF of the middle of the peak
FE_MIN_PROM = 8.0           # grey levels
FE_STRONG = 0.5             # of the strongest peak, to leave out map detail
FE_TOL = 2.0                # px; a centre within this of the fitted line is an inlier
FE_RANSAC = 400
FE_SEED = 20261220          # fixed random seed for the line search
FE_POOL = 8                 # seed search: darkness max-pooled over FE_POOL x FE_POOL px blocks
FE_DARK = 60                # ... a block is "dark" above this (0-255 darkness)
FE_RUNFRAC = 0.70           # seed: a column is the frame when this share of the side's rows is dark in it (with 5 blocks of slack)
FE_OUT_LIGHT = 0.35         # seed: and the 4-10 blocks outside it hold less than this share of dark (paper)
FE_DENS_TIE = 0.10          # seed: lines whose inside print is within this of the best count as equals (outermost wins)
FE_IN_DENSE = 0.40          # seed: and the 4-24 blocks inside it hold at least this share of dark (map, not a legend box)
# checks that refuse (all frozen):
FE_MIN_SHARE = 0.60         # inliers / profiles sampled, per side, at least
FE_MAX_RMS = 1.2            # px, inlier centres about the fitted line, at most
FE_MAX_PARALLEL = 0.30      # degrees between opposite sides, at most
FE_MAX_SQUARE = 0.50        # degrees off perpendicular between adjacent sides, at most
FE_H_M = 15 * 1852.0        # a sheet is 15' of latitude high (1' of latitude = 1852 m +-0.5% over 8-24 N)
FE_MAX_H_ERR = 0.04         # relative error of frame height against FE_H_M at 1:50,000 and FE_DPI
FE_ASPECT = (0.90, 1.01)    # width / height = cos(lat) * 1.007 over 8-24 N is 0.92 to 0.997


def _fe_gray(path, dpi=FE_DPI):
    ds = gdal.OpenEx(str(path), open_options=[f"DPI={dpi}"])
    a = ds.ReadAsArray()
    if a.ndim == 2:
        return 255.0 - a.astype(np.float32)
    return 255.0 - (a[:3].astype(np.float32).sum(0) / 3.0)


def _fe_seeds(A):
    """A starting line for each side, found from the raster alone: the outermost column (row, for T and B) that is
    dark along FE_RUNFRAC of the side, with paper outside it and dense print inside it (the map, not a legend box). Returns {side: (m, c)} in index space of A (vertical
    x = m*y + c, horizontal y = m*x + c), or None for a side with no such line."""
    from scipy.ndimage import maximum_filter1d
    P = FE_POOL
    h, w = (A.shape[0] // P) * P, (A.shape[1] // P) * P
    D = A[:h, :w].reshape(h // P, P, w // P, P).max((1, 3)) > FE_DARK
    hh, ww = D.shape
    out = {}
    for side in "LRTB":
        O = {"L": D, "R": D[:, ::-1], "T": D.T, "B": D.T[:, ::-1]}[side]
        n_along, n_across = O.shape
        rows = np.arange(int(n_along * SPAN[0]), int(n_along * SPAN[1]))
        Dd = maximum_filter1d(O, 5, axis=1)[rows]                       # slack for a slightly tilted line
        frac = Dd.mean(0)
        lim = int(n_across * 0.35)
        # candidate lines: dark along the side, paper outside, print inside. A legend or title box also has a long
        # edge, but less print inside it than the map has, so the best-supported line wins; of lines nearly as well
        # supported (a thin neatline inside a thick border) the outermost wins.
        cand = []
        for j in range(10, lim):
            if frac[j] >= FE_RUNFRAC and O[rows][:, max(0, j - 10):j - 3].mean() < FE_OUT_LIGHT:
                dens = float(O[rows][:, j + 4:j + 25].mean())
                if dens >= FE_IN_DENSE:
                    cand.append((j, dens))
        c0 = None
        if cand:
            clusters, cur = [], [cand[0]]
            for x in cand[1:]:
                if x[0] - cur[-1][0] <= 3:
                    cur.append(x)
                else:
                    clusters.append(cur); cur = [x]
            clusters.append(cur)
            score = [max(d for _, d in cl) for cl in clusters]
            best = max(score)
            c0 = next(cl[0][0] for cl, sc_ in zip(clusters, score) if sc_ >= best - FE_DENS_TIE)
        if c0 is None:
            out[side] = None
            continue
        # the line's tilt: the first dark block per row within a window about c0, then a trimmed straight fit
        pts = []
        for i in rows:
            seg = O[i, max(0, c0 - 12):c0 + 13]
            nz = np.flatnonzero(seg)
            if len(nz):
                pts.append((i, max(0, c0 - 12) + nz[0]))
        # RANSAC, not a median fit: labels and ticks outside the frame pull the first dark block outward on up to
        # a third of the rows, and they must be outvoted rather than averaged in
        f = _fe_line(np.array([p[0] for p in pts], float), np.array([p[1] for p in pts], float),
                     np.random.default_rng(FE_SEED))
        if not f:
            out[side] = None
            continue
        m, c = f[1], f[0] - f[1] * f[2]
        # back to the original orientation (block units), then to pixels of A
        if side == "R":   m, c = -m, ww - 1 - c
        elif side == "B": m, c = -m, hh - 1 - c
        out[side] = (m, P * (c + 0.5) - 0.5)
    return out


def _fe_profiles(A, m, c, t0, t1, vertical):
    """Cross-profiles of darkness A (index space) along a line x = m*t + c (vertical) or y = m*t + c (horizontal).
    Returns (positions t, profiles [n, 2*REACH+1]); a profile averages FE_STRIP rows along the line."""
    Ah = A if vertical else A.T
    H, W = Ah.shape
    offs = np.arange(-FE_REACH, FE_REACH + 1, dtype=np.float32)
    ts = np.arange(int(t0), int(t1), FE_STEP)
    rows = ts[:, None] + np.arange(FE_STRIP)[None, :]                       # n, strip
    ok = (rows.min(1) >= 0) & (rows.max(1) < H)
    ts, rows = ts[ok], rows[ok]
    pos = (m * rows + c)[:, :, None] + offs[None, None, :]                  # n, strip, offs
    i0 = np.floor(pos).astype(np.int64)
    fr = (pos - i0).astype(np.float32)
    ok = (i0.min((1, 2)) >= 0) & (i0.max((1, 2)) + 1 < W)
    ts, rows, i0, fr = ts[ok], rows[ok], i0[ok], fr[ok]
    r = rows[:, :, None]
    prof = (Ah[r, i0] * (1 - fr) + Ah[r, i0 + 1] * fr).mean(1)
    return ts, prof, offs


def _fe_centre(prof, offs, pick):
    """Centre of the printed line in one profile (offset from the seed line, px), or None. Same method as
    _line_centre, with the shoulders and window scaled to 300 ppi."""
    sh, n = FE_SHOULDER, len(prof)
    cands = []
    for i in range(sh, n - sh):
        if prof[i] >= prof[i - 1] and prof[i] >= prof[i + 1]:
            prom = prof[i] - max(prof[i - sh], prof[i + sh])
            if prom > FE_MIN_PROM:
                cands.append((i, prom))
    if not cands:
        return None
    top = max(p for _, p in cands)
    cands = [i for i, p in cands if p >= FE_STRONG * top and abs(offs[i]) <= pick]
    if not cands:
        return None
    i = min(cands, key=lambda j: abs(offs[j]))
    base0 = min(prof[i - sh], prof[i + sh])
    lim = prof[i] - 0.15 * (prof[i] - base0)
    lo = hi = i
    while lo > 0 and prof[lo - 1] >= lim: lo -= 1
    while hi < n - 1 and prof[hi + 1] >= lim: hi += 1
    mid = (lo + hi) / 2
    mi = int(round(mid))
    base = max(prof[max(0, mi - sh)], prof[min(n - 1, mi + sh)])
    w = np.arange(mi - FE_HALF, mi + FE_HALF + 1)
    w = w[(w >= 0) & (w < n)]
    v = np.clip(prof[w] - base, 0, None)
    if v.sum() <= 0:
        return None
    return float((offs[w] * v).sum() / v.sum())


def _fe_line(ts, d, rng):
    """Robust straight line d = a + b*(t - tm) through (ts, d): RANSAC on pairs, then least squares on the inliers
    until the inlier set stops changing. Returns (a, b, tm, inlier mask) or None."""
    if len(ts) < 12:
        return None
    tm = float(np.mean(ts))
    x = ts - tm
    best, best_cost = None, None
    span = x.max() - x.min()
    for _ in range(FE_RANSAC):
        i, j = rng.choice(len(x), 2, replace=False)
        if abs(x[i] - x[j]) < 0.25 * span:
            continue
        b = (d[j] - d[i]) / (x[j] - x[i]); a = d[i] - b * x[i]
        r = np.abs(d - (a + b * x))
        inl = r < FE_TOL
        cost = (-int(inl.sum()), float(r[inl].sum()))
        if best_cost is None or cost < best_cost:
            best, best_cost = inl, cost
    if best is None or best.sum() < 8:
        return None
    inl = best
    for _ in range(8):
        b, a = np.polyfit(x[inl], d[inl], 1)
        new = np.abs(d - (a + b * x)) < FE_TOL
        if new.sum() < 8 or (new == inl).all():
            break
        inl = new
    b, a = np.polyfit(x[inl], d[inl], 1)
    return float(a), float(b), tm, inl


def frame_edges(path, dpi=FE_DPI):
    """Whole-edge frame finder. Reads the raster only (nothing from the PDF's own georeference or XMP).
    Returns {"corners": {k: {"px", "ok", "edges"}}, "lines", "ok" (all four corners), "why" (list of refusals),
    "W", "H", "dpi", "mpp", "checks"}; corners are in pixels of the sheet rendered at `dpi`, pixel-edge
    convention (pixel i spans [i, i+1)). Refuses (ok False) rather than guess."""
    out = {"corners": {}, "lines": {}, "ok": False, "why": [], "dpi": dpi, "mpp": 0.0254 / dpi * 50000, "checks": {}}
    A = _fe_gray(path, dpi)
    H, W = A.shape
    out["W"], out["H"] = W, H
    L = _fe_seeds(A)
    for side in "LRTB":
        out["lines"][side] = {"ok": False}
        if L[side] is None:
            out["why"].append(f"{side}: no frame line found to start from")
    if any(v is None for v in L.values()):
        return out
    sc = {}
    for k, (v, h) in {"NW": ("L", "T"), "NE": ("R", "T"), "SE": ("R", "B"), "SW": ("L", "B")}.items():
        (vm, vc), (hm, hc) = L[v], L[h]
        y = (hm * vc + hc) / (1 - hm * vm)
        sc[k] = (vm * y + vc, y)

    def cross(vert, horiz):
        (vm, vc), (hm, hc) = vert, horiz
        y = (hm * vc + hc) / (1 - hm * vm)
        return vm * y + vc, y
    rng = np.random.default_rng(FE_SEED)
    ends = {"L": ("NW", "SW", 1), "R": ("NE", "SE", 1), "T": ("NW", "NE", 0), "B": ("SW", "SE", 0)}
    for side in "LRTB":
        a_, b_, axis = ends[side]
        vertical = side in "LR"
        t0 = min(sc[a_][axis], sc[b_][axis]) + FE_END
        t1 = max(sc[a_][axis], sc[b_][axis]) - FE_END
        m, c = L[side]
        info = {"ok": False}
        res = None
        for pick in FE_PICK:
            if t1 <= t0 + 400:
                break
            ts, prof, offs = _fe_profiles(A, m, c, t0, t1, vertical)
            if len(ts) < 12:
                break
            dd = [_fe_centre(p, offs, pick) for p in prof]
            have = np.array([x is not None for x in dd])
            if have.sum() < 12:
                res = None
                break
            tsh, dsh = ts[have].astype(float) + FE_STRIP / 2.0, np.array([x for x in dd if x is not None], float)
            res = _fe_line(tsh, dsh, rng)
            if res is None:
                break
            a, b, tm, inl = res
            m, c = m + b, c + a - b * tm       # fitted line is the next seed
            info.update({"n_profiles": len(ts), "n_peak": int(have.sum()), "n_inlier": int(inl.sum())})
            info["share"] = int(inl.sum()) / len(ts)
            info["rms"] = float(np.sqrt(np.mean((dsh[inl] - (a + b * (tsh[inl] - tm))) ** 2)))
        if res is not None:
            # index space -> pixel-edge convention (pixel i spans [i, i+1))
            info.update({"m": m, "c": c + 0.5 - 0.5 * m, "ok": True})
        out["lines"][side] = info
    for side, info in out["lines"].items():
        if not info["ok"]:
            out["why"].append(f"{side}: no line found")
        elif info["share"] < FE_MIN_SHARE:
            info["ok"] = False; out["why"].append(f"{side}: kept {info['share']:.2f} < {FE_MIN_SHARE}")
        elif info["rms"] > FE_MAX_RMS:
            info["ok"] = False; out["why"].append(f"{side}: rms {info['rms']:.2f} > {FE_MAX_RMS}")
    if all(out["lines"][s].get("m") is not None for s in "LRTB"):
        ln = {s: out["lines"][s] for s in "LRTB"}
        P = {}
        for k, (v, h) in {"NW": ("L", "T"), "NE": ("R", "T"), "SE": ("R", "B"), "SW": ("L", "B")}.items():
            P[k] = cross((ln[v]["m"], ln[v]["c"]), (ln[h]["m"], ln[h]["c"]))
        ang = lambda s: math.degrees(math.atan(ln[s]["m"]))   # angle off the image axis
        par_h, par_v = abs(ang("T") - ang("B")), abs(ang("L") - ang("R"))
        # a rotation by theta gives the vertical lines x = m*y + c slope -tan(theta) and the horizontal ones y = m*x + c slope +tan(theta)
        sq = [abs(ang(v) + ang(h)) for v, h in (("L", "T"), ("L", "B"), ("R", "T"), ("R", "B"))]
        hgt = (math.dist(P["NW"], P["SW"]) + math.dist(P["NE"], P["SE"])) / 2
        wid = (math.dist(P["NW"], P["NE"]) + math.dist(P["SW"], P["SE"])) / 2
        exp_h = FE_H_M / out["mpp"]
        out["checks"] = {"parallel_h_deg": par_h, "parallel_v_deg": par_v, "square_deg": max(sq),
                         "height_px": hgt, "width_px": wid, "height_err": hgt / exp_h - 1, "aspect": wid / hgt}
        if max(par_h, par_v) > FE_MAX_PARALLEL:
            out["why"].append(f"opposite sides {max(par_h, par_v):.2f} deg apart > {FE_MAX_PARALLEL}")
        if max(sq) > FE_MAX_SQUARE:
            out["why"].append(f"adjacent sides {max(sq):.2f} deg off square > {FE_MAX_SQUARE}")
        if abs(hgt / exp_h - 1) > FE_MAX_H_ERR:
            out["why"].append(f"height {hgt:.0f} px vs {exp_h:.0f} expected ({hgt / exp_h - 1:+.3f})")
        if not FE_ASPECT[0] <= wid / hgt <= FE_ASPECT[1]:
            out["why"].append(f"aspect {wid / hgt:.3f} outside {FE_ASPECT}")
        sheet_ok = not any(w.startswith(("opposite", "adjacent", "height", "aspect")) for w in out["why"])
        for k, (v, h) in {"NW": ("L", "T"), "NE": ("R", "T"), "SE": ("R", "B"), "SW": ("L", "B")}.items():
            out["corners"][k] = {"px": list(P[k]), "edges": [v, h], "ok": bool(sheet_ok and ln[v]["ok"] and ln[h]["ok"])}
        out["ok"] = all(c["ok"] for c in out["corners"].values())
    return out


def quad_ok(c, expect):
    """Does the proposed quad look like the cell it claims to be?

    A per-edge fit can be beautiful and still be on the wrong line — the second
    detector locks onto a grid line or the sheet edge with a low residual and
    sails through the per-edge gate. What it cannot fake is the shape of the
    whole sheet. The cell is 15' x 15', so its width/height ratio is fixed by
    its latitude, and an edge that has jumped a few hundred pixels throws that
    ratio by tens of percent. Edges also have to be near the image axes — the
    measured worst skew over the series is 0.61 degrees — and near parallel.
    """
    P = {k: c[k]["px"] for k in ("NW", "NE", "SE", "SW")}
    top = math.dist(P["NW"], P["NE"]); bot = math.dist(P["SW"], P["SE"])
    lft = math.dist(P["NW"], P["SW"]); rgt = math.dist(P["NE"], P["SE"])
    if min(top, bot, lft, rgt) < 100:
        return False, "degenerate"
    if abs(top - bot) / max(top, bot) > 0.03 or abs(lft - rgt) / max(lft, rgt) > 0.03:
        return False, "opposite edges disagree"
    ang = lambda a, b: math.degrees(math.atan2(P[b][1] - P[a][1], P[b][0] - P[a][0]))
    if max(abs(ang("NW", "NE")), abs(ang("SW", "SE"))) > 1.5:
        return False, "edge not near the image axis"
    if expect:
        got = ((top + bot) / 2) / ((lft + rgt) / 2)
        if abs(got - expect) / expect > 0.03:
            return False, f"aspect {got:.3f} vs {expect:.3f}"
    return True, ""


def truth(pdf):
    """The sheet's own NEATLINE corners, for checking the detector against."""
    import re
    ds = gdal.Open(str(pdf))
    gt = ds.GetGeoTransform(can_return_null=True) or gdal.GCPsToGeoTransform(ds.GetGCPs() or [])
    nl = ds.GetMetadata().get("NEATLINE")
    if not gt or not nl:
        return None
    inv = gdal.InvGeoTransform(gt)
    px = [gdal.ApplyGeoTransform(inv, x, y) for x, y in
          (tuple(map(float, m.split())) for m in re.findall(r"(-?\d+\.?\d*\s-?\d+\.?\d*)", nl))]
    uniq = []
    for q in px:
        if all(math.dist(q, u) > 1 for u in uniq):
            uniq.append(q)
    if len(uniq) < 4:
        return None
    cx = sum(a for a, _ in uniq) / len(uniq)
    cy = sum(b for _, b in uniq) / len(uniq)
    pick = lambda sx, sy: max(uniq, key=lambda q: sx * (q[0] - cx) + sy * (q[1] - cy))
    return {"NW": pick(-1, -1), "NE": pick(1, -1), "SE": pick(1, 1), "SW": pick(-1, 1)}


def sheets():
    return json.loads((WORK / "sheets.json").read_text())


def expect_aspect(pdf):
    """The width/height the printed cell must have, from its own latitude."""
    ds = gdal.Open(str(pdf))
    m = xmp_corners(ds)
    if not m:
        return None
    lat = (m[1] + m[3]) / 2
    return math.cos(math.radians(lat)) * 111320 / 110540


def xmp_corners(ds):
    md = ds.GetMetadata("xml:XMP") or ds.GetMetadata()
    blob = md[0] if isinstance(md, list) else " ".join(f"{k}={v}" for k, v in md.items())
    want = {}
    for key in ("ll_lat", "ll_long", "ur_lat", "ur_long"):
        m = re.search(rf"{key}[\"'=:>\s]+([+-]?\d+\.?\d*)", blob)
        if not m:
            return None
        want[key] = float(m.group(1))
    return (want["ll_long"], want["ll_lat"], want["ur_long"], want["ur_lat"])


def cmd_validate(limit):
    import random
    rows = [r for r in sheets() if r["kind"] == "pdf"]
    random.seed(7)
    random.shuffle(rows)
    taken, lost, done, fail = [], 0, 0, 0
    for r in rows:
        if done >= limit:
            break
        pdf = WORK / "pdfs" / (Path(r["file"]).stem.strip() + ".pdf")
        if not pdf.exists():
            continue
        t = truth(pdf)
        if not t:
            continue
        done += 1
        try:
            got = corners(pdf, expect_aspect(pdf))
        except Exception:
            got = None
        if not got:
            fail += 1
            continue
        c, _, W, H, _ = got
        mpp = 0.25 * 111320 * 0.95 / abs(c["NE"]["px"][0] - c["NW"]["px"][0])
        for k, v in c.items():
            d = math.dist(v["px"], t[k])
            if v["ok"]:
                taken.append((r["sheet"], k, d, d * mpp))
            elif d < 20:
                lost += 1
    n = done * 4
    print(f"{done} sheets, {fail} gave no answer")
    print(f"proposed {len(taken)} of {n} corners ({len(taken)/n*100:.0f}%); "
          f"{lost} correct ones held back")
    if not taken:
        return
    d = sorted(x[2] for x in taken)
    q = lambda p: d[min(len(d) - 1, int(p * len(d)))]
    print(f"error of what it proposed, px: median {q(.5):.2f}  p95 {q(.95):.2f}  max {d[-1]:.2f}")
    g = sorted(x[3] for x in taken)
    print(f"                        metres: median {g[len(g)//2]:.1f}  max {g[-1]:.1f}")
    wrong = [x for x in taken if x[2] > 20]
    print(f"proposed but wrong by >20 px: {len(wrong)}" + (f"  {wrong[:3]}" if wrong else "  — none"))


def ground_aspect(sheet):
    """The same shape check, for a sheet with no GeoPDF: off its known cell."""
    import csv
    rows = [r for r in csv.DictReader(open(WORK / "corners.csv")) if r["sheet"] == sheet]
    if len(rows) != 4:
        return None
    lat = sum(float(r["lat"]) for r in rows) / 4
    return math.cos(math.radians(lat)) * 111320 / 110540


def cmd_propose(limit):
    out_dir = WORK / "gcp"
    out_dir.mkdir(parents=True, exist_ok=True)
    n = free = 0
    for r in sheets():
        if r["kind"] != "jpg" or (limit and n >= limit):
            continue
        jpg = WORK / "jpgs" / (Path(r["file"]).stem.strip() + ".jpg")
        if not jpg.exists():
            continue
        try:
            got = corners(jpg, ground_aspect(r['sheet']))
        except Exception as e:
            print(f"  {r['sheet']}: {e}")
            continue
        if not got:
            print(f"  {r['sheet']}: no answer")
            continue
        c, lines, W, H, (qok, why) = got
        sure = [k for k, v in c.items() if v["ok"]]
        free += len(sure)
        (out_dir / f"{r['sheet']}.proposed.json").write_text(json.dumps({
            "sheet": r["sheet"], "size": [W, H],
            "corners": {k: {"px": [round(v["px"][0], 1), round(v["px"][1], 1)],
                            "ok": v["ok"]} for k, v in c.items()},
            "edges": {k: {"m": round(v["m"], 6), "c": round(v["c"], 1), "ok": v["ok"],
                          "res": round(v["res"], 2)} for k, v in lines.items()},
        }, indent=1))
        edges = "".join(k if lines[k]["ok"] else "·" for k in "LRTB")
        print(f"  {r['sheet']:<8} edges {edges}   corners {''.join(k[0] if c[k]['ok'] else '·' for k in ('NW','NE','SE','SW'))}"
              f"   {len(sure)}/4 proposed")
        n += 1
    print(f"\n{n} sheets, {free} of {n*4} corners proposed -> {out_dir}/")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "validate"
    lim = int(sys.argv[2]) if len(sys.argv) > 2 else (60 if cmd == "validate" else 0)
    {"validate": cmd_validate, "propose": cmd_propose}[cmd](lim)
