"""Small CRNN+CTC reader for the printed grade label beside a tick. Local, no network.

Same contract as tick_reader.read_all: read_all_nn(image, axis) -> {"full": v|None, "whole": v|None}
(plus "conf"), so false_accept.py and score_sample.py score it unchanged. Needs torch: use the
work/ocr/.venv-train interpreter.

The locator (tick_locate) finds the label's glyph chain. A stacked label (23g / 40') is joined into
one line, so every label is the same character sequence: whole digits, g, two minute digits
("114g70", "20g40"); a whole-grade label is "114g". The strict reading below accepts nothing else.
Empty output means abstain.
"""
import re
import sys
from pathlib import Path

import numpy as np
import torch
from PIL import Image
from torch import nn

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tick_locate  # noqa: E402

H, W = 32, 192
VOCAB = "0123456789g"  # CTC index 0 is blank
WHOLE = {"longitude": (3, 100, 130), "latitude": (2, 10, 27)}


def text_for(value, whole_only=False):
    """Label text for a tick value: 114.7 -> '114g70'; whole-only 114.0 -> '114g'."""
    w = int(value + 1e-6)
    if whole_only:
        return f"{w}g"
    return f"{w}g{int(round((value - w) * 100)):02d}"


def value_from_text(text, axis):
    """('full'|'whole', value) from a decoded string, or None. Strict: nothing else is accepted."""
    n, lo, hi = WHOLE[axis]
    m = re.fullmatch(rf"(\d{{{n}}})g(\d)0", text)
    if m and lo <= int(m[1]) <= hi:
        return "full", int(m[1]) + int(m[2]) / 10
    m = re.fullmatch(rf"(\d{{{n}}})g", text)
    if m and lo <= int(m[1]) <= hi:
        return "whole", float(int(m[1]))
    return None


def candidates(g, axis, top=3):
    """Glyph chains that could be the label: 3-9 blobs, nearest the usual length first."""
    n = WHOLE[axis][0]
    ch = [c for c in tick_locate.chains(g) if 3 <= len(c) <= 9]
    return sorted(ch, key=lambda c: abs(len(c) - (n + 3)))[:top]


def _cut(g, b, p):
    x0, y0, x1, y1 = b
    return g[max(0, y0 - p):y1 + p, max(0, x0 - p):x1 + p]


def label_region(g, chain):
    """One-line uint8 image, height H, width <= W: the label's first line, then its second line."""
    x0, y0, x1, y1 = tick_locate.box(chain)
    p = max(4, int((y1 - y0) * 0.3))
    parts = [_cut(g, (x0, y0, x1, y1), p)]
    sb = tick_locate.second_line_box(chain, g)
    if sb:
        parts.append(_cut(g, sb, p))
    out = []
    for a in parts:
        im = Image.fromarray(a)
        out.append(np.array(im.resize((max(1, round(im.width * H / im.height)), H), Image.BILINEAR)))
        out.append(np.full((H, 6), 255, np.uint8))
    return fit(np.concatenate(out[:-1], axis=1))


def fit(img):
    """Squeeze to at most W wide, pad right with white to exactly W."""
    if img.shape[1] > W:
        img = np.array(Image.fromarray(img).resize((W, H), Image.BILINEAR))
    return np.pad(img, ((0, 0), (0, W - img.shape[1])), constant_values=255)


def whole_crop(g):
    """Fallback input when no chain is found: the whole crop squeezed to one line (trains abstaining)."""
    return fit(np.array(Image.fromarray(g).resize((max(1, round(g.shape[1] * H / g.shape[0])), H), Image.BILINEAR)))


def masked(im, axis):
    """The crop with every candidate label chain (and its second line) whitened: no label left."""
    g = np.array(im.convert("L"))
    for ch in candidates(g, axis):
        x0, y0, x1, y1 = tick_locate.box(ch)
        p = int((y1 - y0) * 0.5)
        g[max(0, y0 - p):y1 + p, max(0, x0 - p):x1 + p] = 255
        sb = tick_locate.second_line_box(ch, g)
        if sb:
            g[max(0, sb[1] - p):sb[3] + p, max(0, sb[0] - p):sb[2] + p] = 255
    return Image.fromarray(g)


def tensor(img):
    return torch.from_numpy((255 - img).astype(np.float32) / 255.0)[None]  # ink = 1


class Net(nn.Module):
    def __init__(self):
        super().__init__()

        def block(i, o):
            return [nn.Conv2d(i, o, 3, padding=1), nn.BatchNorm2d(o), nn.ReLU()]
        self.cnn = nn.Sequential(*block(1, 32), nn.MaxPool2d(2), *block(32, 64), nn.MaxPool2d(2),
                                 *block(64, 128), *block(128, 128), nn.MaxPool2d((2, 1)))
        self.proj = nn.Linear(128 * (H // 8), 128)
        self.rnn = nn.GRU(128, 96, bidirectional=True, batch_first=True)
        self.out = nn.Linear(192, len(VOCAB) + 1)

    def forward(self, x):  # (B,1,H,W) -> (T,B,C) log-probs, T = W / 4
        f = self.cnn(x)
        b, c, h, w = f.shape
        f = self.proj(f.permute(0, 3, 1, 2).reshape(b, w, c * h))
        f, _ = self.rnn(f)
        return self.out(f).log_softmax(-1).permute(1, 0, 2)


def decode(logp):
    """Greedy CTC decode of (T,C) log-probs -> (text, confidence = lowest kept-frame probability)."""
    p, idx = logp.exp().max(-1)
    s, last, conf = [], 0, []
    for i, q in zip(idx.tolist(), p.tolist()):
        if i != last and i != 0:
            s.append(VOCAB[i - 1])
            conf.append(q)
        last = i
    return "".join(s), (min(conf) if conf else 0.0)


def load(path):
    net = Net()
    net.load_state_dict(torch.load(path, map_location="cpu"))
    return net.eval()


@torch.no_grad()
def read_all_nn(im, axis, net):
    g = np.array(im.convert("L"))
    best = {"full": None, "whole": None, "conf": 0.0}
    for ch in candidates(g, axis):
        text, conf = decode(net(tensor(label_region(g, ch))[None])[:, 0])
        v = value_from_text(text, axis)
        if v and conf > best["conf"]:
            best = {"full": v[1] if v[0] == "full" else None,
                    "whole": v[1] if v[0] == "whole" else None, "conf": conf}
    return best


# ---- Constrained scoring: P(expected label | crop) among every legal label on the axis -------------
# (Strauss et al. 2016 style: score the candidate with the CTC forward pass instead of trusting a free
# read.) The lexicon is every tick label the axis can print: whole.minutes for each tenth, plus the
# whole-grade form of each whole grade. The threshold tau and the floor on log p(expected) are set on
# validation sheets (calibrate_nn.py), never on the test crops.
_LEX = {}


def lexicon(axis):
    """[(value, form, text)] for every legal label: form 'full' (114g70) or 'whole' (114g)."""
    if axis not in _LEX:
        n, lo, hi = WHOLE[axis]
        out = []
        for t in range(lo * 10, hi * 10 + 10):
            v = t / 10
            out.append((v, "full", text_for(v)))
            if t % 10 == 0:
                out.append((v, "whole", text_for(v, True)))
        _LEX[axis] = out
    return _LEX[axis]


@torch.no_grad()
def read_lex(im, axis, net):
    """{'axis', 'chains': [{'lp': log p(text | chain) for every lexicon entry, 'free': greedy text}]}."""
    g = np.array(im.convert("L"))
    lex = lexicon(axis)
    flat = torch.tensor([VOCAB.index(c) + 1 for _, _, t in lex for c in t], dtype=torch.long)
    lens = torch.tensor([len(t) for _, _, t in lex], dtype=torch.long)
    chains = []
    for ch in candidates(g, axis):
        lp = net(tensor(label_region(g, ch))[None])[:, 0]  # (T, C)
        T = lp.shape[0]
        loss = torch.nn.functional.ctc_loss(lp[:, None, :].expand(T, len(lex), lp.shape[1]), flat,
                                            torch.full((len(lex),), T, dtype=torch.long), lens,
                                            blank=0, reduction="none", zero_infinity=False)
        chains.append({"lp": [round(-x, 3) for x in loss.tolist()], "free": decode(lp)[0]})
    return {"axis": axis, "chains": chains}


def posterior(entry, expected):
    """(P(expected | crop) among the lexicon, log p(expected text)), best chain; (0, -inf) if no chain."""
    lex = lexicon(entry["axis"])
    idx = [i for i, (v, f, _) in enumerate(lex) if abs(v - expected) < 1e-6]
    best = (0.0, float("-inf"))
    if not idx:
        return best
    for ch in entry["chains"]:
        lp = torch.tensor(ch["lp"])
        le = torch.logsumexp(lp[idx], 0).item()
        post = float(np.exp(le - torch.logsumexp(lp, 0).item()))
        if le > best[1]:
            best = (post, le)
    return best
