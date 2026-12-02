"""v4: v3 plus a line-joining candidate for stacked labels. Same weights, same scoring, new candidates.

The locator (tick_locate.chains) puts the two lines of a stacked label (`23G,` over `60'`) into two separate
chains, and second_line_box often lands on the wrong ink. Here, for each chain A that could be a first line, every chain
B just below it and lined up with it is tried as the second line; the region is A, a gap, then B, as in label_region.
Candidates: the v2 ones (top 3 by score_v2) plus up to MAX_STACK joined pairs, best first by score_v2(A).
Only used with read_lex_v4; thresholds are set on validation sheets by calibrate_nn_v2.py (V4=1)."""
import numpy as np
import torch
from PIL import Image

import tick_locate
from tick_nn import H, decode, fit, lexicon, tensor, _cut, VOCAB
from tick_nn_v2 import candidates_v2, split_chain, score_v2
from tick_score_v2 import _CTC
from tick_v3 import enhance_im

MAX_STACK = 4


def region(g, chain, sb):
    x0, y0, x1, y1 = tick_locate.box(chain)
    p = max(4, int((y1 - y0) * 0.3))
    parts = [_cut(g, (x0, y0, x1, y1), p)]
    if sb:
        parts.append(_cut(g, sb, p))
    out = []
    for a in parts:
        im = Image.fromarray(a)
        out.append(np.array(im.resize((max(1, round(im.width * H / im.height)), H), Image.BILINEAR)))
        out.append(np.full((H, 6), 255, np.uint8))
    return fit(np.concatenate(out[:-1], axis=1))


def stacked_pairs(g, axis):
    """[(chain A, box of chain B)] with B just under A, lined up, similar glyph height."""
    allc = [p for c in tick_locate.chains(g) for p in split_chain(c) if 2 <= len(p) <= 12]
    out = []
    for A in allc:
        if not 3 <= len(A) <= 6:
            continue
        ax0, ay0, ax1, ay1 = tick_locate.box(A)
        h = float(np.median([b[3] for b in A]))
        for B in allc:
            if B is A or not 2 <= len(B) <= 4:
                continue
            bx0, by0, bx1, by1 = tick_locate.box(B)
            hb = float(np.median([b[3] for b in B]))
            if (ay1 - 0.3 * h <= by0 <= ay1 + 1.6 * h and abs(bx0 - ax0) <= 1.2 * h
                    and 0.6 <= hb / h <= 1.5 and min(bx1, ax1) - max(bx0, ax0) > 0):
                out.append((A, (bx0, by0, bx1, by1)))
    out.sort(key=lambda t: score_v2(t[0], g, axis))
    seen, res = set(), []
    for A, sb in out:
        k = (tuple(A), sb)
        if k not in seen:
            seen.add(k); res.append((A, sb))
    return res[:MAX_STACK]


@torch.no_grad()
def read_lex_v4(im, axis, net, enhance=True):
    if enhance:
        im = enhance_im(im)
    g = np.array(im.convert("L"))
    lex = lexicon(axis)
    flat = torch.tensor([VOCAB.index(c) + 1 for _, _, t in lex for c in t], dtype=torch.long)
    lens = torch.tensor([len(t) for _, _, t in lex], dtype=torch.long)
    cands = [(ch, tick_locate.second_line_box(ch, g), False) for ch in candidates_v2(g, axis)] \
        + [(a, b, True) for a, b in stacked_pairs(g, axis)]
    chains = []
    for ch, sb, joined in cands:
        lp = net(tensor(region(g, ch, sb))[None])[:, 0]
        T = lp.shape[0]
        loss = _CTC(lp[:, None, :].expand(T, len(lex), lp.shape[1]), flat, torch.full((len(lex),), T, dtype=torch.long),
                    lens, blank=0, reduction="none", zero_infinity=False)
        free = decode(lp)[0]
        ft = torch.tensor([VOCAB.index(c) + 1 for c in free], dtype=torch.long)
        lf = -_CTC(lp[:, None, :], ft[None], torch.tensor([T]), torch.tensor([len(free)]), blank=0, reduction="none",
                   zero_infinity=False)[0].item()
        chains.append({"lp": [round(-x, 3) for x in loss.tolist()], "free": free, "lpfree": round(lf, 3), "joined": joined})
    return {"axis": axis, "v2": True, "chains": chains}
