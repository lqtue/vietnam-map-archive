"""v2 scoring: LLR against every legal alternative plus a guard against the free path. Needs torch (work/ocr/.venv-train).

read_lex_v2(im, axis, net) -> {"axis", "chains": [{"lp": log p(each legal label), "free": greedy text, "lpfree": log p(free text)}]}
  over the candidates_v2 chains. Every number is a CTC forward sum (log probability of the text, all alignments).
pairs(entry, v) -> [(llr, guard)] per chain for expected value v:
  llr   = log p(v) - max over legal labels of other values of log p(label)   (v's two forms, 114g00 and 114g, count together)
  guard = log p(v) - log p(free greedy text)
accept_v2: some chain has llr >= tau and guard >= g (any chain passes both tests). whole=False: see pairs.
masked_v2: the crop with every candidates_v2 chain (and its second line) whitened.
"""
import numpy as np
import torch
from PIL import Image

import tick_locate
from tick_nn import decode, label_region, lexicon, tensor
from tick_nn_v2 import candidates_v2

_CTC = torch.nn.functional.ctc_loss


@torch.no_grad()
def read_lex_v2(im, axis, net, cands=candidates_v2):
    from tick_nn import VOCAB
    g = np.array(im.convert("L"))
    lex = lexicon(axis)
    flat = torch.tensor([VOCAB.index(c) + 1 for _, _, t in lex for c in t], dtype=torch.long)
    lens = torch.tensor([len(t) for _, _, t in lex], dtype=torch.long)
    chains = []
    for ch in cands(g, axis):
        lp = net(tensor(label_region(g, ch))[None])[:, 0]
        T = lp.shape[0]
        loss = _CTC(lp[:, None, :].expand(T, len(lex), lp.shape[1]), flat, torch.full((len(lex),), T, dtype=torch.long),
                    lens, blank=0, reduction="none", zero_infinity=False)
        free = decode(lp)[0]
        ft = torch.tensor([VOCAB.index(c) + 1 for c in free], dtype=torch.long)
        lf = -_CTC(lp[:, None, :], ft[None], torch.tensor([T]), torch.tensor([len(free)]), blank=0, reduction="none",
                   zero_infinity=False)[0].item()
        chains.append({"lp": [round(-x, 3) for x in loss.tolist()], "free": free, "lpfree": round(lf, 3)})
    return {"axis": axis, "v2": True, "chains": chains}


def read_lex_v21(im, axis, net):
    """v2.1: chains from candidates_v21 (extended to the outer glyphs)."""
    from tick_nn_v2 import candidates_v21
    return read_lex_v2(im, axis, net, candidates_v21)


def pairs(entry, v, whole=True):
    """whole=False (v2w): v counts only in its full form (21g00); a whole-grade reading (21g) stays among the rivals,
    so a stacked or cut label read as a bare whole grade can no longer pass. Costs the labels printed as whole grade only."""
    lex = lexicon(entry["axis"])
    idx = [i for i, (val, form, _) in enumerate(lex) if abs(val - v) < 1e-6 and (whole or form == "full")]
    if not idx:
        return []
    out = []
    for ch in entry["chains"]:
        lp = torch.tensor(ch["lp"])
        le = torch.logsumexp(lp[idx], 0).item()
        rest = lp.clone(); rest[idx] = float("-inf")
        out.append((le - rest.max().item(), le - ch["lpfree"]))
    return out


def accept_v2(entry, v, tau, g, whole=True):
    return any(a >= tau and b >= g for a, b in pairs(entry, v, whole))


def masked_v2(im, axis):
    g = np.array(im.convert("L"))
    for ch in candidates_v2(g, axis, top=99):
        x0, y0, x1, y1 = tick_locate.box(ch)
        p = int((y1 - y0) * 0.5)
        sb = tick_locate.second_line_box(ch, g)
        g[max(0, y0 - p):y1 + p, max(0, x0 - p):x1 + p] = 255
        if sb:
            g[max(0, sb[1] - p):sb[3] + p, max(0, sb[0] - p):sb[2] + p] = 255
    return Image.fromarray(g)
