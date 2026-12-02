"""Guarded whole-grade form for reader v3 (env NN_WHOLE_GUARD=1 in false_accept.py). New code only; v3 is unchanged.

A bare whole grade (`116G,` with no minutes) may count for an expected whole-grade tick only on a chain where
  (i)   the crop covers every place the minutes could sit (below the label, and right of it), nothing clipped,
  (ii)  those places are blank: no ink left after long rules (>= LINE x glyph height) are removed, and
        tick_locate.second_line_box finds nothing,
  (iii) the CTC score passes the v2 LLR test with the whole form in the numerator (pairs_guard).
Only an integer expected value has a whole form in the lexicon (tick_nn.lexicon), so a non-integer value is scored
exactly as in v2w. Where the guard fails the whole form stays a rival, as in v2w (NN_NOWHOLE=1).

read_lex_v3g stores, next to the v3 chains, raw guard features per chain, so thresholds are tuned offline without
the net. Regions are measured in units of the chain's median glyph height h (the raised G makes the box taller).
"""
import json
import os

import numpy as np
from scipy import ndimage as ndi

import tick_locate
from tick_v3 import enhance_im

LINE = 2.5  # rules: ink runs at least LINE*h long (vertical or horizontal) are removed before counting
# grid of region settings stored per chain; the frozen choice is one point of it (PARAMS)
TOPS, BOTS, SIDES, RIGHTS, THRS = (0.0, 0.3), (1.5, 2.2), (0.5, 1.0), (1.5, 3.0), (140, 190)
PARAMS = {"top": 0.0, "bot": 2.2, "side": 0.5, "right": 1.5, "thr": 140, "max_ink": 0.03}  # frozen 2026-12-02 (tick-whole-guard.md)
if os.environ.get("NN_WG_PARAMS"):  # tuning only
    PARAMS = {**PARAMS, **json.loads(os.environ["NN_WG_PARAMS"])}


def _key(*a):
    return "_".join(str(x) for x in a)


def _ink_after_rules(g, box, h, thr):
    """Count ink pixels (g < thr) inside box (x0, y0, x1, y1, clipped to the image) once long rules are removed."""
    x0, y0, x1, y1 = box
    H, W = g.shape
    L = max(3, int(round(LINE * h)))
    wx0, wy0, wx1, wy1 = max(0, x0 - L), max(0, y0 - L), min(W, x1 + L), min(H, y1 + L)
    m = g[wy0:wy1, wx0:wx1] < thr
    v = ndi.binary_opening(m, structure=np.ones((L, 1), bool))
    hz = ndi.binary_opening(m, structure=np.ones((1, L), bool))
    rules = ndi.binary_dilation(v | hz, iterations=1)
    m = m & ~rules
    cx0, cy0, cx1, cy1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if cx1 <= cx0 or cy1 <= cy0:
        return 0
    return int(m[cy0 - wy0:cy1 - wy0, cx0 - wx0:cx1 - wx0].sum())


def features(g, chain):
    """Raw guard features of one chain on gray image g (the enhanced crop)."""
    H, W = g.shape
    x0, y0, x1, y1 = tick_locate.box(chain)
    h = float(np.median([b[3] for b in chain]))
    f = {"W": W, "H": H, "box": [x0, y0, x1, y1], "h": h,
         "second": tick_locate.second_line_box(chain, g) is not None}
    for thr in THRS:
        for t in TOPS:
            for b in BOTS:
                for s in SIDES:
                    f[_key("below", t, b, s, thr)] = _ink_after_rules(
                        g, (int(x0 - s * h), int(y1 + t * h), int(x1 + s * h), int(y1 + b * h)), h, thr)
        for r in RIGHTS:
            f[_key("right", r, thr)] = _ink_after_rules(g, (int(x1), int(y0 - 0.2 * h), int(x1 + r * h), int(y1 + 0.5 * h)), h, thr)
    return f


def guard_ok(f, p=None, detail=False):
    """True when the chain's minutes places are fully inside the crop and blank under parameters p."""
    p = p or PARAMS
    if p.get("force"):  # attack test only: guard always passes, to list what it has to stop
        return True
    x0, y0, x1, y1 = f["box"]
    h = f["h"]
    cover = (x0 - p["side"] * h >= 0 and x1 + max(p["side"], p["right"]) * h <= f["W"]
             and y1 + p["bot"] * h <= f["H"] and y0 - 0.2 * h >= 0)
    area_b = (x1 - x0 + 2 * p["side"] * h) * (p["bot"] - p["top"]) * h
    ib = f[_key("below", p["top"], p["bot"], p["side"], p["thr"])]
    ir = f[_key("right", p["right"], p["thr"])]
    ok = cover and not f["second"] and ib <= p["max_ink"] * h * h and ir <= p["max_ink"] * h * h
    return (ok, cover, ib, ir, area_b) if detail else ok


def read_lex_v3g(im, axis, net):
    """read_lex_v3 plus entry["guard"]: one feature dict per chain (same order as entry["chains"])."""
    return read_lex_g(enhance_im(im), axis, net)


def read_lex_g(enh, axis, net):
    """Same on an image that is already enhanced."""
    from tick_nn_v2 import candidates_v2
    from tick_score_v2 import read_lex_v2
    kept = []

    def cands(g, ax):
        c = candidates_v2(g, ax)
        kept.extend(features(g, ch) for ch in c)
        return c

    e = read_lex_v2(enh, axis, net, cands)
    assert len(kept) == len(e["chains"])
    e["guard"] = kept
    return e


def pairs_guard(entry, v, p=None):
    """pairs(entry, v) with the whole form of v in the numerator on chains whose guard passes (needs entry["guard"])."""
    import torch
    from tick_nn import lexicon
    if "guard" not in entry:
        raise KeyError("NN_WHOLE_GUARD=1 needs a read made by read_lex_v3g (no 'guard' in this cache entry)")
    lex = lexicon(entry["axis"])
    full = [i for i, (val, form, _) in enumerate(lex) if abs(val - v) < 1e-6 and form == "full"]
    both = [i for i, (val, form, _) in enumerate(lex) if abs(val - v) < 1e-6]
    if not full:
        return []
    out = []
    for ch, f in zip(entry["chains"], entry["guard"]):
        idx = both if guard_ok(f, p) else full
        lp = torch.tensor(ch["lp"])
        le = torch.logsumexp(lp[idx], 0).item()
        rest = lp.clone(); rest[idx] = float("-inf")
        out.append((le - rest.max().item(), le - ch["lpfree"]))
    return out


def accept_guard(entry, v, tau, g, p=None):
    return any(a >= tau and b >= g for a, b in pairs_guard(entry, v, p))
