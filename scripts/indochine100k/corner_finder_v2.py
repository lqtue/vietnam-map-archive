#!/usr/bin/env python3
"""Frame-corner finder v2: measure the middle of the map's own frame line to a fraction of a pixel, and say how sure it is.
Rule, parameters and results: docs/research/corner-finder-v2.md. Run from the repo root (python with numpy, scipy, PIL).
The side finder (side_finder_325.py) is imported and left as it is; v2 keeps its line choice and replaces the centre measurement.
  python3 scripts/indochine100k/corner_finder_v2.py dev          # 1st edition, Tuệ's yes/no answers (development, NOT a blind test)
  python3 scripts/indochine100k/corner_finder_v2.py dev25        # 1:25,000, the 16 sheets Tuệ checked (development)
  VMA_TILES_R2=1 python3 scripts/indochine100k/corner_finder_v2.py fetch25 dev|test   # overview + 4 whole-side strips per sheet (R2 tiles only)
  python3 scripts/indochine100k/corner_finder_v2.py run25 test   # fresh test sheets -> work/indochine-25k/corner-v2/run-test.json
Sides are handled in the side finder's layout: (cross, along); a line is v = a + b t (t = x for top/bottom, t = y for left/right)."""
import json, math, os, sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import side_finder_325 as SF
import corner_audit_325 as CA

ROOT = CA.ROOT
SIDES, HORIZ, INSIDE, CORNER_SIDES = SF.SIDES, SF.HORIZ, SF.INSIDE, SF.CORNER_SIDES

# Fixed parameters (docs/research/corner-finder-v2.md). Set on the development data; frozen by a commit before the fresh fetch.
P2 = dict(
    NEAR=40, FAR=280,                                      # the window along each side: 40 to 280 px from the corner (the audit's window), the frame is not straight over a whole side
    WIN_A=10, A_BOUND=6.0, A_TOL=1.0, RES_A=0.6,           # pass A: profile window +-10 px, the line within 6 px of the rough one, RANSAC tolerance 1 px, residual up to 60% of the height (a neighbouring line may sit in the window)
    WIN=7, MU_BOUND=2.5, STEP=4, STRIP=8,                  # pass B: window +-7 px; centre within 2.5 px of pass A's line; a profile every 4 px, 8 px wide
    SIGMAS=(0.5, 0.6, 0.7, 0.9, 1.15, 1.5, 1.9, 2.5), MU_STEP=0.2,   # model grid (bump width) and centre step; the centre is refined by a parabola
    A_MIN=8.0, RES_MAX=0.4, SIG_MAX=2.5,                 # kept profile: bump height, residual / height, width below its bound
    RS_TOL=0.6, RS_DRAWS=300, SEED=20261209,               # RANSAC tolerance (px), draws, seed
    N_MIN=20, FRAC_MIN=0.5, SPAN_MIN=0.6, SCALE_MAX=0.7,   # kept samples, share of the window's profiles on the line, span of the window, residual scale limit (px)
    W_MIN=1.0, W_MAX=9.0, W_VAR=1.0,                       # line width (2.355 s): limits (px), MAD / median limit
    SE_MAX=1.0, HALF_MAX=2.0, BLOCK=60,                    # corner standard error limit (px), split-half distance limit (px), block length of the split (px)
    PARA_MAX=0.006, ORTHO_MAX=0.006, MOVE_MAX=90.0,        # frame checks on the picked sides (as the side finder); live-corner distance limit
    INNER_MIN=3, INNER_MAX=11, INNER_TOT=12, INNER_FRAC=0.6, INNER_ON=1,   # a double line: another line 3-11 px further inside, on 60% of the window's profiles, is the map's edge (at most 20 px in all)
    SLOPE_LOCAL=0.01,                                      # a local line's tilt within 0.01 of the picked side's
)


# ---------------------------------------------------------------- centre measurement
_BANKS = {}


def _bank(win):
    if win in _BANKS:
        return _BANKS[win]
    x = np.arange(-win, win + 1, dtype=float)
    mus = np.arange(-win + 2, win - 1, P2["MU_STEP"])
    combos, Pm, wA = [], [], []
    for s in P2["SIGMAS"]:
        for mu in mus:
            X = np.stack([np.ones_like(x), x, np.exp(-(x - mu) ** 2 / (2 * s * s))], 1)
            pinv = np.linalg.pinv(X)
            Pm.append(np.eye(len(x)) - X @ pinv); wA.append(pinv[2]); combos.append((s, mu))
    _BANKS[win] = (x, np.array(combos), np.array(Pm), np.array(wA), len(mus))
    return _BANKS[win]


def measure_profiles(Y, c0f, win, bound, res_max=None):
    """Y (n, 2 win + 1): darkness profiles across a line, centred on round(c0f) (a rough line). Model per profile:
    b0 + b1 x + A exp(-(x - mu)^2 / 2 s^2), least squares on a grid of (s, mu), A > 0, mu within `bound` of c0f;
    mu refined by a parabola over the grid's error curve. Returns arrays mu (relative to round(c0f)), A, s, ok."""
    x, combos, Pm, wA, nm = _bank(win)
    n = len(Y)
    sse = np.empty((n, len(combos)))
    for c in range(len(combos)):
        R = Y @ Pm[c]
        sse[:, c] = (R * Y).sum(1)
    A = Y @ wA.T
    mu = combos[:, 1][None, :]
    off = (c0f - np.round(c0f))[:, None]
    bad = (A <= 0) | (np.abs(mu - off) > bound)
    sse = np.where(bad, np.inf, sse)
    best = np.argmin(sse, 1)
    rows = np.arange(n)
    smin = sse[rows, best]
    mu_best = combos[best, 1].copy(); s_best = combos[best, 0]
    k = best % nm
    ok_p = (k > 0) & (k < nm - 1)
    lo = np.where(ok_p, sse[rows, np.maximum(best - 1, 0)], np.inf); hi = np.where(ok_p, sse[rows, np.minimum(best + 1, len(combos) - 1)], np.inf)
    with np.errstate(invalid="ignore", divide="ignore"):
        den = lo - 2 * smin + hi
        d = np.where(np.isfinite(lo) & np.isfinite(hi) & (den > 1e-12), 0.5 * (lo - hi) / den, 0.0)
    mu_best = mu_best + np.clip(d, -1, 1) * P2["MU_STEP"]
    Ab = A[rows, best]
    rms = np.sqrt(smin / Y.shape[1])
    ok = np.isfinite(smin) & (Ab >= P2["A_MIN"]) & (rms <= (P2["RES_MAX"] if res_max is None else res_max) * Ab) & (s_best < P2["SIG_MAX"] - 1e-9)
    ok &= np.abs(mu_best - off[:, 0]) < bound - 0.05
    return mu_best, Ab, s_best, ok


def dark_pieces(sid, side):
    """The darkness arrays (cross, along) of one side's pieces, as the side finder cuts them (4 strips + the 2 corner windows), without the map masks."""
    from PIL import Image
    sh = SF.load_live()[sid]
    h = side in HORIZ
    pcs = []
    for k in range(SF.P["N_STRIPS"]):
        f = SF.STRIPS / f"{sid}_{side}{k}.png"
        if f.exists():
            x0, y0 = json.loads(f.with_suffix(".json").read_text())
            pcs.append((np.asarray(Image.open(f).convert("RGB")) / 255.0, x0, y0))
    for c_ in SIDES[side]:
        f = CA.CROPS / f"{sid}_{c_}.png"
        if not f.exists():
            continue
        wx0, wy0 = json.loads(f.with_suffix(".json").read_text())
        img = np.asarray(Image.open(f).convert("RGB")) / 255.0
        cx, cy = sh["corners"][c_]
        a, b = SF.live_line(sh, side)
        inw = 1 if (c_ in ("NW", "SW") if h else c_ in ("NW", "NE")) else -1
        t_c = cx if h else cy
        ta, tb = sorted((t_c + inw * SF.P["CW_NEAR"], t_c + inw * SF.P["CW_FAR"]))
        tm = (ta + tb) / 2; vm = a + b * tm
        if h:
            xa, xb = int(ta - wx0), int(tb - wx0); ya, yb = int(vm - 100 - wy0), int(vm + 100 - wy0)
        else:
            ya, yb = int(ta - wy0), int(tb - wy0); xa, xb = int(vm - 100 - wx0), int(vm + 100 - wx0)
        xa, ya = max(xa, 0), max(ya, 0); xb, yb = min(xb, img.shape[1]), min(yb, img.shape[0])
        if xb - xa < 100 or yb - ya < 100:
            continue
        pcs.append((img[ya:yb, xa:xb], wx0 + xa, wy0 + ya))
    out = []
    for rgb, x0, y0 in pcs:
        arr = rgb if h else rgb.transpose(1, 0, 2)
        out.append(dict(D=100 - CA.lab_chroma(arr)[0], o_along=x0 if h else y0, o_cross=y0 if h else x0))
    return out


def side_samples(pieces, a, b, t_lo, t_hi, win, bound, res_max=None):
    """Centre samples along the line (a, b) for along-positions in [t_lo, t_hi]: (t, v, width) in full-image px, and how many profiles were tried."""
    out = []; tried = 0
    for pc in pieces:
        Dk = pc["D"]
        nc, na = Dk.shape
        ts = np.arange(2, na - P2["STRIP"] - 2, P2["STEP"])
        if len(ts) == 0:
            continue
        tc = pc["o_along"] + ts + P2["STRIP"] / 2
        c0f = a + b * tc - pc["o_cross"]
        c0i = np.round(c0f).astype(int)
        keep = (c0i - win >= 0) & (c0i + win < nc) & (tc >= t_lo) & (tc <= t_hi)
        if not keep.any():
            continue
        ts, tc, c0f, c0i = ts[keep], tc[keep], c0f[keep], c0i[keep]
        Y = np.stack([Dk[c - win:c + win + 1, t:t + P2["STRIP"]].mean(1) for c, t in zip(c0i, ts)])
        mu, A, s, ok = measure_profiles(Y, c0f, win, bound, res_max)
        tried += len(ts)
        for i in np.flatnonzero(ok):
            out.append((float(tc[i]), float(pc["o_cross"] + c0i[i] + mu[i]), float(2.355 * s[i])))
    return out, tried


# ---------------------------------------------------------------- robust line
def huber_line(t, v, iters=25):
    tm = t.mean()                                    # fit on centred t for stability
    a, b = np.polyfit(t - tm, v, 1)[::-1]
    for _ in range(iters):
        r = v - (a + b * (t - tm))
        sc = max(1.4826 * np.median(np.abs(r - np.median(r))), 0.1)
        k = 1.345 * sc
        w = np.where(np.abs(r) <= k, 1.0, k / np.maximum(np.abs(r), 1e-12))
        b2, a2 = np.polyfit(t - tm, v, 1, w=np.sqrt(w))
        done = abs(a2 - a) + abs(b2 - b) < 1e-9
        a, b = a2, b2
        if done:
            break
    return a - b * tm, b


def robust_line(t, v, seed, tol):
    """RANSAC (tolerance tol) then Huber. Returns dict(a, b, inl mask, scale, n) or None."""
    t, v = np.asarray(t, float), np.asarray(v, float)
    if len(t) < 3:
        return None
    rng = np.random.RandomState(seed)
    best, bm = -1, None
    span = t.max() - t.min()
    for _ in range(P2["RS_DRAWS"]):
        i, j = rng.choice(len(t), 2, replace=False)
        if abs(t[j] - t[i]) < 0.3 * span:
            continue
        b = (v[j] - v[i]) / (t[j] - t[i]); a = v[i] - b * t[i]
        m = np.abs(v - (a + b * t)) <= tol
        if m.sum() > best:
            best, bm = m.sum(), m
    if bm is None or bm.sum() < 3:
        return None
    a, b = huber_line(t[bm], v[bm])
    r = v - (a + b * t)
    sc = max(1.4826 * np.median(np.abs(r[bm] - np.median(r[bm]))), 0.05)
    lim = max(tol, 3 * sc)
    for _ in range(2):
        inl = np.abs(v - (a + b * t)) <= lim
        if inl.sum() < 3:
            return None
        a, b = huber_line(t[inl], v[inl])
    inl = np.abs(v - (a + b * t)) <= lim
    r = (v - (a + b * t))[inl]
    scale = float(max(1.4826 * np.median(np.abs(r - np.median(r))), 0.05))
    return dict(a=float(a), b=float(b), inl=inl, scale=scale, n=int(inl.sum()))


def line_se(t_in, scale, t_c):
    """Standard error (px) of the fitted line at along-position t_c: residual scale x sqrt(1 / n_eff + (t_c - mean)^2 / Sxx), n_eff = n / 2."""
    n = len(t_in); neff = max(n / 2.0, 2.0)
    sxx = float(((t_in - t_in.mean()) ** 2).sum()) / 2.0 + 1e-9
    return scale * math.sqrt(1.0 / neff + (t_c - t_in.mean()) ** 2 / sxx)


def band_blank(pieces, a, b, ta, tb, s_in, d0, d1):
    """How much ink lies in the band between two parallel lines (the line (a, b) shifted d0 and d1 px inward, the 2 px next to each left out):
    the 90th percentile of the along-averaged darkness (over 8 px along, every 4 px) of the pixels in the band, minus the median darkness
    of the band's outer 20 px outside the line. Small = a blank band (paper) between the lines."""
    vals = []; ref = []
    for pc in pieces:
        Dk = pc["D"]; nc, na = Dk.shape
        for t in range(2, na - P2["STRIP"] - 2, P2["STEP"]):
            tc = pc["o_along"] + t + P2["STRIP"] / 2
            if not (ta <= tc <= tb):
                continue
            c0 = a + b * tc - pc["o_cross"]
            r0, r1 = sorted((int(round(c0 + s_in * (d0 + 2))), int(round(c0 + s_in * (d1 - 2)))))
            o0, o1 = sorted((int(round(c0 - s_in * 24)), int(round(c0 - s_in * 4))))
            if r0 < 0 or r1 >= nc or o0 < 0 or o1 >= nc or r1 <= r0:
                continue
            vals.append(Dk[r0:r1 + 1, t:t + P2["STRIP"]].mean(1)); ref.append(np.median(Dk[o0:o1 + 1, t:t + P2["STRIP"]]))
    if not vals:
        return None
    return float(np.percentile(np.concatenate(vals), 90) - np.median(ref))


def innermost(pieces, a, b, ta, tb, s_in):
    """A double line: from the line (a, b), look 3 to 18 px further in (s_in = +1 / -1: the cross direction towards the map) for another straight line that is
    present in at least INNER_FRAC of the window's profiles; the innermost such line is the map's edge. Repeats from the new line, 20 px in all at most.
    Returns (a, b, px moved, band ink of each move)."""
    moved = 0.0; bands = []
    while moved < P2["INNER_TOT"]:
        best = None
        for d in range(P2["INNER_MIN"], P2["INNER_MAX"] + 1):
            if moved + d > P2["INNER_TOT"]:
                break
            smp, tried = side_samples(pieces, a + s_in * d, b, ta, tb, P2["WIN"], 1.5)
            if tried and len(smp) >= max(P2["N_MIN"], P2["INNER_FRAC"] * tried):
                t = np.array([q[0] for q in smp]); v = np.array([q[1] for q in smp])
                f = robust_line(t, v, 7, P2["RS_TOL"])
                if f is not None and f["n"] >= max(P2["N_MIN"], P2["INNER_FRAC"] * tried) and f["scale"] <= P2["SCALE_MAX"]:
                    best = (f["a"], f["b"], d)
        if best is None:
            break
        bands.append(band_blank(pieces, a, b, ta, tb, s_in, 0, best[2]))
        a, b = best[0], best[1]; moved += best[2]
    return a, b, moved, bands


def measure_local(pieces, a0, b0, t_corner, inward, seed, s_in=0):
    """The frame line of one side near one corner. t_corner: the corner's along-position (rough); inward: +1 / -1, the direction along the side
    away from the corner. Window: NEAR..FAR px from the corner along the side. Pass A looks for the line within A_BOUND px of the rough line
    (a0, b0), pass B re-centres on what pass A found and measures to a fraction of a pixel.
    Returns dict(ok, why, a, b, scale, n, span, width, wvar, t, v, inl, frac)."""
    ta, tb = sorted((t_corner + inward * P2["NEAR"], t_corner + inward * P2["FAR"]))
    smp, tried = side_samples(pieces, a0, b0, ta, tb, P2["WIN_A"], P2["A_BOUND"], P2["RES_A"])
    if len(smp) < P2["N_MIN"]:
        return dict(ok=False, why=f"pass A: only {len(smp)} samples", tried=tried)
    t = np.array([q[0] for q in smp]); v = np.array([q[1] for q in smp])
    fa = robust_line(t, v, seed, P2["A_TOL"])
    if fa is None:
        return dict(ok=False, why="pass A: no line through the samples", tried=tried)
    la, lb = fa["a"], fa["b"]
    moved, bands = 0.0, []
    if P2["INNER_ON"] and s_in:
        la, lb, moved, bands = innermost(pieces, la, lb, ta, tb, s_in)
    smp, tried = side_samples(pieces, la, lb, ta, tb, P2["WIN"], P2["MU_BOUND"])
    if len(smp) < P2["N_MIN"]:
        return dict(ok=False, why=f"pass B: only {len(smp)} samples", tried=tried)
    t = np.array([q[0] for q in smp]); v = np.array([q[1] for q in smp]); wd = np.array([q[2] for q in smp])
    fit = robust_line(t, v, seed + 1, P2["RS_TOL"])
    if fit is None:
        return dict(ok=False, why="pass B: no line through the samples", tried=tried)
    inl = fit["inl"]; n = fit["n"]
    span = float((t[inl].max() - t[inl].min()) / (P2["FAR"] - P2["NEAR"]))
    wm = float(np.median(wd[inl])); wv = float(1.4826 * np.median(np.abs(wd[inl] - wm)) / max(wm, 1e-9))
    info = dict(a=fit["a"], b=fit["b"], scale=fit["scale"], n=n, span=span, width=wm, wvar=wv, t=t, v=v, inl=inl, tried=tried, wd=wd,
                frac=n / max(tried, 1), shift=float(fit["a"] + fit["b"] * t_corner - (a0 + b0 * t_corner)), inner=moved, bands=bands)
    if n < P2["N_MIN"]:
        return dict(ok=False, why=f"only {n} samples on the line", **info)
    if span < P2["SPAN_MIN"]:
        return dict(ok=False, why="samples cover too little of the window", **info)
    if info["frac"] < P2["FRAC_MIN"]:
        return dict(ok=False, why="the line is missing along much of the window", **info)
    if fit["scale"] > P2["SCALE_MAX"]:
        return dict(ok=False, why="residual scale too large", **info)
    if not (P2["W_MIN"] <= wm <= P2["W_MAX"]):
        return dict(ok=False, why="line width out of range", **info)
    if wv > P2["W_VAR"]:
        return dict(ok=False, why="line width varies", **info)
    return dict(ok=True, why="", **info)


def cross(hs, vs):
    """Crossing of a horizontal line y = a_h + b_h x and a vertical line x = a_v + b_v y."""
    ah, bh = hs["a"], hs["b"]; av, bv = vs["a"], vs["b"]
    y = (ah + bh * av) / (1 - bh * bv)
    return av + bv * y, y


def split_halves(sd):
    """Corner-side lines fitted on alternate BLOCK-px blocks of the samples: two lines, or None."""
    t, v = sd["t"][sd["inl"]], sd["v"][sd["inl"]]
    out = []
    for h in (0, 1):
        m = (np.floor(t / P2["BLOCK"]).astype(int) % 2) == h
        if m.sum() < 8:
            return None
        a, b = huber_line(t[m], v[m]); out.append(dict(a=a, b=b))
    return out


def corner_estimate(h, v):
    """Corner from a horizontal and a vertical local line measurement. Returns dict(ok, why, xy, se, half)."""
    x, y = cross(h, v)
    se_h = line_se(h["t"][h["inl"]], h["scale"], x); se_v = line_se(v["t"][v["inl"]], v["scale"], y)
    se = math.hypot(se_h, se_v)
    res = dict(ok=True, why="", xy=(float(x), float(y)), se=float(se))
    sh_, sv_ = split_halves(h), split_halves(v)
    res["half"] = float(math.dist(cross(sh_[0], sv_[0]), cross(sh_[1], sv_[1]))) if sh_ and sv_ else None
    if se > P2["SE_MAX"]:
        res.update(ok=False, why=f"corner standard error {se:.2f} px")
    elif res["half"] is None:
        res.update(ok=False, why="too few samples to split")
    elif res["half"] > P2["HALF_MAX"]:
        res.update(ok=False, why=f"split-half distance {res['half']:.1f} px")
    return res


# ---------------------------------------------------------------- the pick stage (the side finder's own, same functions and values)
def pick_side(pieces, a0, b0, s_in, L, side):
    """The side finder's line choice, unchanged: lines in each piece, families along the side, the frame group, its innermost line.
    Returns dict(ok, why, a, b) = the coarse line (trimmed fit of the chosen family's centres, as the side finder)."""
    P = SF.P
    per = []
    for pc in pieces:
        g, why = SF.piece_lines(pc, a0, b0, s_in)
        per.append(dict(name=pc["name"], lines=g, why=why, t=pc["o_along"], b0=b0))
    fams = SF.families(per)
    for f in fams:
        ci = [g["si"] - g["so"] for _, g in f["members"] if g["si"] is not None and g["so"] is not None]
        so = [g["so"] for _, g in f["members"] if g["so"] is not None]
        f["contrast"] = float(np.mean(ci)) if len(ci) >= 2 else None
        f["outside"] = float(np.mean(so)) if len(so) >= 2 else None
        soi = [g["soi"] for _, g in f["members"] if g["soi"] is not None]
        f["outside_ink"] = float(np.mean(soi)) if len(soi) >= 2 else None
    elig = [f for f in fams if f["contrast"] is not None and f["contrast"] >= P["SIDE_CONTRAST"] and f["outside"] <= P["SIDE_OUTSIDE"]]
    if not fams:
        return dict(ok=False, why="no line seen in 3 pieces")
    if not elig:
        return dict(ok=False, why="no line has map inside and none outside")
    tm = float(np.mean([g["t"] for f in elig for _, g in f["members"]]))
    at = lambda f: f["a"] + f["b"] * tm
    first = max(elig, key=lambda f: f["contrast"])
    group = [f for f in fams if 0 <= (at(f) - at(first)) * s_in <= P["FRAME_MAX"] and (f is first or f["outside_ink"] is None or f["outside_ink"] <= P["FRAME_INK"])]
    top = max(group, key=lambda f: at(f) * s_in)
    pts = [p for _, g in top["members"] for p in g["pts"]]
    t = np.array([q[0] for q in pts]); v = np.array([q[1] for q in pts])
    aa, bb = top["a"], top["b"]
    for _ in range(3):
        m = np.abs(v - (aa + bb * t)) <= P["TRIM"]
        if m.sum() < 12:
            return dict(ok=False, why="fit lost its points")
        bb, aa = np.polyfit(t[m], v[m], 1)
    return dict(ok=True, why="", a=float(aa), b=float(bb), group=len(group), edge_at=float(at(top)), first_at=float(at(first)))


# ---------------------------------------------------------------- one sheet
INWARD_ALONG = {("top", "NW"): 1, ("top", "NE"): -1, ("bottom", "SW"): 1, ("bottom", "SE"): -1,
                ("left", "NW"): 1, ("left", "SW"): -1, ("right", "NE"): 1, ("right", "SE"): -1}


def pick_sheet(pieces_by_side, prior, dims):
    """The side finder's line choice for the four sides: {side: dict(ok, why, a, b)}."""
    return {s_: pick_side(pieces_by_side[s_], prior[s_][0], prior[s_][1], INSIDE[s_], dims[s_], s_) for s_ in SIDES}


def frame_checks(picks):
    """Opposite picked sides parallel, adjacent squares (as the side finder). Returns {side: reason}."""
    bad = {}
    for p, q in (("top", "bottom"), ("left", "right")):
        if picks[p]["ok"] and picks[q]["ok"] and abs(picks[p]["b"] - picks[q]["b"]) > P2["PARA_MAX"]:
            bad[p] = bad[q] = "opposite sides not parallel"
    for h in ("top", "bottom"):
        for v in ("left", "right"):
            if picks[h]["ok"] and picks[v]["ok"] and abs(picks[h]["b"] + picks[v]["b"]) > P2["ORTHO_MAX"]:
                bad.setdefault(h, "adjacent sides not square"); bad.setdefault(v, "adjacent sides not square")
    return bad


def measure_sheet(dpieces, picks, live=None, seed_base=0):
    """dpieces {side: pieces with D}, picks from pick_sheet. Returns {corner: dict(ok, why, xy, se, half, ...)} and the line measurements."""
    bad = frame_checks(picks)
    out, lines = {}, {}
    for k, (c_, (hn, vn)) in enumerate(CORNER_SIDES.items()):
        ph, pv = picks[hn], picks[vn]
        if not ph["ok"]:
            out[c_] = dict(ok=False, why=f"{hn}: {ph['why']}"); continue
        if not pv["ok"]:
            out[c_] = dict(ok=False, why=f"{vn}: {pv['why']}"); continue
        if hn in bad or vn in bad:
            out[c_] = dict(ok=False, why=bad.get(hn) or bad.get(vn)); continue
        x0, y0 = cross(ph, pv)                     # the rough corner: where the picked side lines cross
        h = measure_local(dpieces[hn], ph["a"], ph["b"], x0, INWARD_ALONG[(hn, c_)], P2["SEED"] + 10 * k, INSIDE[hn])
        v = measure_local(dpieces[vn], pv["a"], pv["b"], y0, INWARD_ALONG[(vn, c_)], P2["SEED"] + 10 * k + 5, INSIDE[vn])
        lines[c_] = (h, v)
        if not h["ok"]:
            out[c_] = dict(ok=False, why=f"{hn} near {c_}: {h['why']}"); continue
        if not v["ok"]:
            out[c_] = dict(ok=False, why=f"{vn} near {c_}: {v['why']}"); continue
        if abs(h["b"] - ph["b"]) > P2["SLOPE_LOCAL"] or abs(v["b"] - pv["b"]) > P2["SLOPE_LOCAL"]:
            out[c_] = dict(ok=False, why="local tilt differs from the side's"); continue
        r = corner_estimate(h, v)
        r.update(shift_h=h["shift"], shift_v=v["shift"], width_h=h["width"], width_v=v["width"], n_h=h["n"], n_v=v["n"], scale_h=h["scale"], scale_v=v["scale"])
        if r["ok"] and live is not None and c_ in live and math.dist(r["xy"], live[c_]) > P2["MOVE_MAX"]:
            r.update(ok=False, why="more than 90 px from the live corner")
        out[c_] = r
    return out, lines


PICKS_1ST = ROOT / "work/indochine-100k/corner-v2-dev/picks.json"


def picks_1st(sid, cache):
    if sid in cache:
        return cache[sid]
    sh = SF.load_live()[sid]
    pieces = {s_: SF.load_pieces(sid, s_) for s_ in SIDES}
    prior = {s_: SF.live_line(sh, s_) for s_ in SIDES}
    dims = {}
    for s_ in SIDES:
        A, B = SF.side_pts(sh, s_)
        dims[s_] = abs((B[0] - A[0]) if s_ in HORIZ else (B[1] - A[1]))
    cache[sid] = pick_sheet(pieces, prior, dims)
    return cache[sid]


def run_1st(sid, cache):
    """1st edition sheet from the cached strips: rough line = live mask sides; the picks are cached on disk (the slow part)."""
    sh = SF.load_live()[sid]
    picks = picks_1st(sid, cache)
    dpieces = {s_: dark_pieces(sid, s_) for s_ in SIDES}
    return measure_sheet(dpieces, picks, sh["corners"])


# ---------------------------------------------------------------- development scoring (1st edition)
YN = ROOT / "work/indochine-100k/corner-audit-325/yn-union"


def dev_truth():
    it = json.loads((YN / "items.json").read_text())["items"]; an = json.loads((YN / "answers.json").read_text())
    rows = []
    for w in it:
        if w["plant"]:
            continue
        a = an.get(str(w["n"]))
        if not a or a["answer"] == "s":
            continue
        if a["answer"] == "y":
            rows.append(dict(sid=w["sheet"], c=w["corner"], ans="y", truth=tuple(w["shown_full"]), kind=w["kind"]))
        else:
            rows.append(dict(sid=w["sheet"], c=w["corner"], ans="n", truth=(w["x0"] + a["x"], w["y0"] + a["y"]), shown=tuple(w["shown_full"]), kind=w["kind"]))
    return rows


def pct(v, q):
    v = sorted(v)
    return v[int(round(q * (len(v) - 1)))] if v else float("nan")


def stats(name, d):
    if not d:
        print(f"  {name}: none"); return
    print(f"  {name}: n={len(d)} median {np.median(d):.2f}  p90 {pct(d, .9):.2f}  max {max(d):.1f}  >3px {sum(x > 3 for x in d)}  >6px {sum(x > 6 for x in d)}")


def dev(out_json=None):
    rows = dev_truth()
    sids = sorted({r["sid"] for r in rows})
    res = {}
    PICKS_1ST.parent.mkdir(parents=True, exist_ok=True)
    cache = json.loads(PICKS_1ST.read_text()) if PICKS_1ST.exists() else {}
    for k, sid in enumerate(sids):
        res[sid] = run_1st(sid, cache)[0]
        if k % 20 == 19:
            print(k + 1, "of", len(sids), flush=True)
            PICKS_1ST.write_text(json.dumps(cache))
    PICKS_1ST.write_text(json.dumps(cache))
    sf = {(r["sid"], r["c"]): r for r in json.loads((ROOT / "work/indochine-100k/side-strips-325/run.json").read_text())}
    ev = dict(n_y=0, n_n=0)
    tab = {"y": [], "n": []}; sf_n = []
    ans = {"y": 0, "n": 0}
    rep = []
    for r in rows:
        v2 = res.get(r["sid"], {}).get(r["c"])
        s0 = sf.get((r["sid"], r["c"]))
        ans[r["ans"]] += 1
        e2 = math.dist(v2["xy"], r["truth"]) if v2 and v2["ok"] else None
        es = math.dist(s0["new"], r["truth"]) if s0 and s0["ok"] else None
        rep.append(dict(sid=r["sid"], c=r["c"], ans=r["ans"], e_v2=e2, e_sf=es, se=v2.get("se") if v2 else None, half=v2.get("half") if v2 else None,
                        why=(v2 or {}).get("why", "")))
        if e2 is not None:
            tab[r["ans"]].append(e2)
        if r["ans"] == "n" and es is not None:
            sf_n.append(es)
    print("truth rows: y", ans["y"], "n", ans["n"])
    for k in ("y", "n"):
        a = sum(1 for x in rep if x["ans"] == k and x["e_v2"] is not None)
        print(f"v2 answered on {k}-corners: {a} of {ans[k]} ({100 * a / max(ans[k], 1):.0f}%)")
    print("v2 distance to truth (y: to the accepted point; n: to Tuệ's click):")
    stats("y corners", tab["y"]); stats("n corners", tab["n"])
    n_both = [x for x in rep if x["ans"] == "n" and x["e_v2"] is not None and x["e_sf"] is not None]
    print("same n corners, both finders answered:", len(n_both))
    stats("  side finder", [x["e_sf"] for x in n_both]); stats("  v2", [x["e_v2"] for x in n_both])
    print("n corners, v2 better than side finder by > 0.5 px:", sum(x["e_sf"] - x["e_v2"] > 0.5 for x in n_both), "; worse by > 0.5 px:", sum(x["e_v2"] - x["e_sf"] > 0.5 for x in n_both))
    sfy = [x for x in rep if x["ans"] == "y" and x["e_sf"] is not None]
    print("side finder on y corners (zero by construction for kind side):", len(sfy))
    ses = [x["se"] for x in rep if x["se"] is not None and x["e_v2"] is not None]
    hs = [x["half"] for x in rep if x["half"] is not None and x["e_v2"] is not None]
    stats("v2 reported SE (px)", ses); stats("v2 split-half distance (px)", hs)
    why = {}
    for x in rep:
        if x["e_v2"] is None:
            k = x["why"].split(":")[-1].strip()[:50]; why[k] = why.get(k, 0) + 1
    print("refusals:", why)
    if out_json:
        Path(out_json).write_text(json.dumps(rep, indent=1))
    return rep


# ---------------------------------------------------------------- the 1:25,000: sheets, draw, fetch, prior
W25 = ROOT / "work/indochine-25k"
V2 = W25 / "corner-v2"
SEED_DRAW, N_TEST = 20261209, 30
C25 = dict(OV=4, ACROSS=260, DARK=150, RULE=0.6, SHIFT_IN=84.0, CHUNK=600, FRAME_W=2210.0, FRAME_H=2925.0, HALF=25, PRIOR_FALLBACK=1)   # PRIOR_FALLBACK: a side the pick refuses is measured around its prior when that came from a detected rule; the pick looks within +-25 px of the prior (set on the 16 sheets: the prior is good to +-3 px, +-15 on a cut edge)    # overview 1/4 scale; strip 260 px across; rule rows: over 60% dark in the middle 60%; prior = outer rule + 84 px inward (16 checked sheets: 84 +-3); a side with no outer rule (the cut edge of a half-sheet) = the opposite side + the frame size (2210 x 2925 px, +-15)


def dev25_ids():
    return list(json.loads((W25 / "frames-checked.json").read_text()))


def test25_ids():
    return json.loads((V2 / "draw.json").read_text())["ids"]


def draw25():
    """30 fresh sheets: catalogue sorted by id, the 16 development sheets removed, random.Random(SEED_DRAW).shuffle, the first 30. Written once."""
    import random
    out = V2 / "draw.json"
    if out.exists():
        sys.exit("the draw exists; it is made once")
    cat = json.loads((W25 / "catalogue.json").read_text())
    dev = set(dev25_ids())
    pool = sorted(c["id"] for c in cat if c["id"] not in dev)
    order = pool[:]
    random.Random(SEED_DRAW).shuffle(order)          # skips (tiles missing on R2) take the next in this order
    names = {c["id"]: c["slug"] for c in cat}
    V2.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(dict(seed=SEED_DRAW, pool=len(pool), n=N_TEST, rule="sorted ids minus the 16 development sheets, random.Random(seed).shuffle, first n",
                                   ids=order[:N_TEST], reserve=order[N_TEST:N_TEST + 6], slugs={i: names[i] for i in order[:N_TEST + 6]}), indent=1))
    print(len(pool), "in the pool;", N_TEST, "drawn")


def _tiles():
    sys.path.insert(0, str(ROOT / "work/core"))
    import socket
    import urllib3.util.connection as c
    c.allowed_gai_family = lambda: socket.AF_INET
    if not os.environ.get("VMA_TILES_R2"):
        sys.exit("set VMA_TILES_R2=1 (tiles host only; never the Worker)")
    from vma_core import iiif as T
    cnt = dict(tiles=0)
    orig = T._vma_get

    def counted(url, **kw):
        cnt["tiles"] += 1
        assert "tiles.maparchive.vn" in url or url.endswith("info.json") or "tiles.maparchive.vn" in T._r2_tile_url(url), url
        return orig(url, **kw)
    T._vma_get = counted
    return T, cnt


def fetch_overview(T, sid):
    from PIL import Image
    f = V2 / "ov" / f"{sid}.png"
    if f.exists():
        return 0
    base = "https://iiif.maparchive.vn/iiif/" + sid
    info = T._cached_info(base); w, h = info["width"], info["height"]
    st = {}
    im = T.fetch_crop_level0(base, 0, 0, w, h, w // C25["OV"], stats=st, max_workers=6)
    if st.get("coverage", 0) < 1:
        print("incomplete overview", sid, st); return 0
    f.parent.mkdir(parents=True, exist_ok=True)
    im.convert("RGB").save(f)
    (V2 / "ov" / f"{sid}.json").write_text(json.dumps(dict(w=w, h=h, scale=w / im.size[0])))
    return 1


def runs(mask, gap=2):
    """Groups of consecutive True positions (gaps up to `gap` bridged): [(start, end)]."""
    idx = np.flatnonzero(mask)
    out = []
    for i in idx:
        if out and i - out[-1][1] <= gap + 1:
            out[-1][1] = int(i)
        else:
            out.append([int(i), int(i)])
    return out


def outer_rules(g):
    """Outermost long dark rule of each side of the overview g (grey 0-255): {side: position in overview px, or None}. A rule: a row (column) that is
    dark over RULE of the middle 60% of the sheet. Looked for in the outer 30% of the sheet."""
    H, W = g.shape
    dark = g < C25["DARK"]
    fy = dark[:, int(.2 * W):int(.8 * W)].mean(1); fx = dark[int(.2 * H):int(.8 * H), :].mean(0)
    out = {}
    for side, f, n, rev in (("top", fy, H, False), ("bottom", fy, H, True), ("left", fx, W, False), ("right", fx, W, True)):
        lo, hi = int(.01 * n), int(.30 * n)
        pos = np.arange(n)
        sel = (pos >= lo) & (pos <= hi) if not rev else (pos >= n - hi) & (pos <= n - lo)
        gr = runs((f >= C25["RULE"]) & sel)
        if not gr:
            out[side] = None; continue
        g0 = gr[-1] if rev else gr[0]
        out[side] = (g0[0] + g0[1]) / 2.0
    return out


def coarse25(sid):
    """The prior for each side, in full-resolution px: {side: (a0, b0=0)}, or None where no rule was found."""
    from PIL import Image
    g = np.asarray(Image.open(V2 / "ov" / f"{sid}.png").convert("L"), float)
    meta = json.loads((V2 / "ov" / f"{sid}.json").read_text())
    r = outer_rules(g)
    out = {}
    for side, p in r.items():
        out[side] = None if p is None else p * meta["scale"] + INSIDE[side] * C25["SHIFT_IN"]
    out["_derived"] = set()
    for side, opp, sgn, ext in (("top", "bottom", -1, C25["FRAME_H"]), ("bottom", "top", 1, C25["FRAME_H"]), ("left", "right", -1, C25["FRAME_W"]), ("right", "left", 1, C25["FRAME_W"])):
        if out[side] is None and out[opp] is not None:
            out[side] = out[opp] + sgn * ext; out["_derived"].add(side)
    return out, meta


def strip_box(side, prior, meta):
    w, h = meta["w"], meta["h"]
    A = C25["ACROSS"]
    if side in HORIZ:
        y0 = int(min(max(0, round(prior - A / 2)), h - A)); return 0, y0, w, A
    x0 = int(min(max(0, round(prior - A / 2)), w - A)); return x0, 0, A, h


def fetch_strips(T, sid):
    from PIL import Image
    pri, meta = coarse25(sid)
    got = 0
    for side in SIDES:
        if pri[side] is None:
            continue
        f = V2 / "strips" / f"{sid}_{side}.png"
        if f.exists():
            continue
        x0, y0, w, h = strip_box(side, pri[side], meta)
        base = "https://iiif.maparchive.vn/iiif/" + sid
        st = {}
        im = T.fetch_crop_level0(base, x0, y0, w, h, w, stats=st, max_workers=6)
        if st.get("coverage", 0) < 1 or im.size != (w, h):
            print("incomplete strip", sid, side, st, im.size); continue
        f.parent.mkdir(parents=True, exist_ok=True)
        im.convert("RGB").save(f); f.with_suffix(".json").write_text(json.dumps([x0, y0])); got += 1
    return got


def fetch25(which, stage, part=None):
    ids = dev25_ids() if which == "dev" else test25_ids()
    if part:                       # "k/n": every n-th sheet from k, so several processes can share the list
        k, n = map(int, part.split("/")); ids = ids[k::n]
    T, cnt = _tiles()
    crops = 0
    for sid in ids:
        crops += fetch_overview(T, sid)
        if stage == "all":
            crops += fetch_strips(T, sid)
    print("crops fetched", crops, "tile requests", cnt["tiles"])


def pieces25(sid, side, light=False):
    """The side's strip cut into CHUNK-px pieces in the side finder's layout. light: darkness only (for the measure stage)."""
    from PIL import Image
    f = V2 / "strips" / f"{sid}_{side}.png"
    if not f.exists():
        return []
    x0, y0 = json.loads(f.with_suffix(".json").read_text())
    rgb = np.asarray(Image.open(f).convert("RGB")) / 255.0
    h = side in HORIZ
    arr = rgb if h else rgb.transpose(1, 0, 2)
    na = arr.shape[1]
    n = max(1, na // C25["CHUNK"])
    edges = np.linspace(0, na, n + 1).astype(int)
    out = []
    for k in range(n):
        ch = arr[:, edges[k]:edges[k + 1]]
        oa = (x0 if h else y0) + int(edges[k]); oc = y0 if h else x0
        if light:
            out.append(dict(D=100 - CA.lab_chroma(ch)[0], o_along=oa, o_cross=oc))
        else:
            Dk, Mm, V, lab = SF.darkness_and_map(ch)
            out.append(dict(name=f"p{k}", D=Dk, M=Mm, V=V, lab=lab, o_along=oa, o_cross=oc))
    return out


def run25(ids):
    """Pick and measure for sheets of the 1:25,000. Returns {sid: dict(corners, picks, prior)}."""
    res = {}
    for k, sid in enumerate(ids):
        pri, meta = coarse25(sid)
        if any(pri[s_] is None for s_ in SIDES) or not all((V2 / "strips" / f"{sid}_{s_}.png").exists() for s_ in SIDES):
            res[sid] = dict(corners={c_: dict(ok=False, why="no outer rule found for a side / strip missing") for c_ in SIDES_CORNERS}, picks=None, prior=pri)
            continue
        prior = {s_: (pri[s_], 0.0) for s_ in SIDES}
        L = {s_: (C25["FRAME_W"] if s_ in HORIZ else C25["FRAME_H"]) for s_ in SIDES}
        half0 = SF.P["HALF"]; SF.P["HALF"] = C25["HALF"]
        try:
            picks = pick_sheet({s_: pieces25(sid, s_) for s_ in SIDES}, prior, L)
        finally:
            SF.P["HALF"] = half0
        for s_ in SIDES:        # a side whose line the pick refused, but whose prior comes from a detected outer rule (good to +-3 px): measure around the prior
            if not picks[s_]["ok"] and s_ not in pri["_derived"] and C25["PRIOR_FALLBACK"]:
                picks[s_] = dict(ok=True, why="", a=float(pri[s_]), b=0.0, fallback=True)
        corners, lines = measure_sheet({s_: pieces25(sid, s_, light=True) for s_ in SIDES}, picks)
        res[sid] = dict(corners=corners, picks=picks, prior=pri, lines=lines)
        if k % 5 == 4:
            print(k + 1, "of", len(ids), flush=True)
    return res


SIDES_CORNERS = ("NW", "NE", "SE", "SW")


def run25_test():
    """The fresh test: v2 (frozen) on the 30 drawn sheets, once. Writes corner-v2/run-test.json (corners, picks, prior). Refuses to overwrite."""
    out = V2 / "run-test.json"
    if out.exists():
        sys.exit("run-test.json exists: the fresh run is made once")
    ids = test25_ids()
    miss = [i for i in ids if not (V2 / "ov" / f"{i}.png").exists()]
    if miss:
        sys.exit(f"overview missing for {miss}: fetch first (or take a reserve sheet from draw.json and say so)")
    res = run25(ids)
    sheets = {}
    for sid in ids:
        r = res[sid]
        cs = {}
        for c_, cr in r["corners"].items():
            cs[c_] = {k: (list(v) if k == "xy" else v) for k, v in cr.items()}
        sheets[sid] = dict(corners=cs, prior={k: v for k, v in r["prior"].items() if k != "_derived"}, derived=sorted(r["prior"].get("_derived", [])),
                           picks={k: {kk: vv for kk, vv in v.items()} for k, v in (r["picks"] or {}).items()})
    out.write_text(json.dumps(dict(version="v2 frozen d554dc34 + fetch options", sheets=sheets), indent=1, default=float))
    n = sum(len(v["corners"]) for v in sheets.values()); a = sum(1 for v in sheets.values() for c in v["corners"].values() if c["ok"])
    print(len(ids), "sheets,", n, "corners,", a, "answered", f"({100 * a / n:.0f}%)")
    why = {}
    for v in sheets.values():
        for c in v["corners"].values():
            if not c["ok"]:
                k = c["why"].split(":")[-1].strip()[:50]; why[k] = why.get(k, 0) + 1
    print("refusals:", why)
    hs = [c["half"] for v in sheets.values() for c in v["corners"].values() if c["ok"] and c.get("half") is not None]
    if hs:
        print("split-half distance: median %.2f p90 %.2f max %.2f" % (np.median(hs), pct(hs, .9), max(hs)))


def dev25():
    """The 16 checked 1:25,000 sheets: Tuệ's corners (yes to a proposal, or clicked) against v2's."""
    F = json.loads((W25 / "frames-checked.json").read_text())
    ids = list(F)
    res = run25(ids)
    d_all, rows = [], []
    ans = ref = 0
    why = {}
    for sid in ids:
        for c_ in SIDES_CORNERS:
            r = res[sid]["corners"][c_]
            tru = F[sid][c_]
            if r["ok"]:
                e = math.dist(r["xy"], tru); d_all.append(e); ans += 1
                rows.append(dict(sid=sid, slug=F[sid]["slug"], c=c_, how=F[sid]["how"][c_], err=e, se=r["se"], half=r["half"]))
            else:
                ref += 1; why[r["why"].split(":")[-1].strip()[:55]] = why.get(r["why"].split(":")[-1].strip()[:55], 0) + 1
    print("1:25k development: answered", ans, "refused", ref, f"({100 * ans / max(ans + ref, 1):.0f}%)")
    stats("v2 vs Tuệ's corner", d_all)
    for how in ("clicked", "proposal, yes"):
        stats("  " + how, [x["err"] for x in rows if x["how"] == how])
    print("refusals:", why)
    return rows, res


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "dev":
        dev(sys.argv[2] if len(sys.argv) > 2 else None)
    elif cmd == "draw25":
        draw25()
    elif cmd == "fetch25":
        fetch25(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "ov", sys.argv[4] if len(sys.argv) > 4 else None)
    elif cmd == "dev25":
        dev25()
    elif cmd == "run25":
        run25_test()
    else:
        sys.exit(__doc__)
