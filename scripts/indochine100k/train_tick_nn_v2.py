"""Train the v2 CRNN tick reader (see docs/research/tick-reader-diagnosis.md, "Proposed v2").

work/ocr/.venv-train/bin/python train_tick_nn_v2.py <out dir> <tess-v2.json> [epochs]   (from the main checkout)

tess-v2.json comes from tick_tess_v2.py (Tesseract votes on each candidates_v2 chain; non-test sheets only).
 - A real crop is kept only when Tesseract read the target on one of its chains; the example is that chain's
   region with the text of the form Tesseract read (full 114g70; whole-grade 114g only with no full read and >= 2 whole votes).
 - No label-erased or other-chain empty examples. Empty examples: crops where no chain is found, plus 3% blanked
   batches; together under 10% of the training examples.
 - Synthetic lines (new each epoch, about 1 per real crop): glyphs cut from training-sheet crops that Tesseract verified
   (never validation or test sheets), composed into random legal labels (whole grades anywhere in the legal range) and
   2-4 digit plain numbers labelled with their digits.
 - The checkpoint is chosen on label-only exact match on Tesseract-clean validation crops (no synthetic). Abstain accuracy is logged.
Seed 20261201. CPU only."""
import json
import random
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import torch
from PIL import Image

import tick_locate
from tick_nn import H, W, WHOLE, Net, decode, fit, label_region, tensor, text_for, whole_crop
from train_tick_nn import SEED, BATCH, augment, encode, is_val, test_sheets

ROOT = Path(__file__).resolve().parents[2]


def attribute(entry):
    """(chain index, text) for the chain Tesseract read the target from, or None."""
    t = entry["target"]
    best = None
    for i, ch in enumerate(entry["chains"]):
        nf = sum(n for k, n in ch["full"].items() if abs(float(k) - t) < 1e-6)
        if nf >= 1 and (best is None or nf > best[0]):
            best = (nf, i)
    if best:
        return best[1], text_for(t)
    if abs(t - round(t)) < 1e-6:
        for i, ch in enumerate(entry["chains"]):
            nw = sum(n for k, n in ch["whole"].items() if abs(float(k) - t) < 1e-6)
            if nw >= 2 and not ch["full"]:
                return i, text_for(t, True)
    return None


def chain_of(entry, i):
    return [tuple(b) for b in entry["chains"][i]["chain"]]


# ---- glyph bank --------------------------------------------------------------------------------------------
def cut_glyphs(g, chain, text, axis):
    """[(char, image, dy, hs)] from a single-line full label. Chain blobs by x: whole digits, G, [comma], two minute
    digits, [minute mark]; the comma and mark are the small blobs. Anything else (fused digits, extra blobs) is skipped."""
    nd = WHOLE[axis][0]
    if len(text) != nd + 3 or tick_locate.second_line_box(chain, g):
        return []
    bl = sorted(chain)
    if len(bl) < nd + 3 or len(bl) > nd + 5:
        return []
    digits, G, rest = bl[:nd], bl[nd], bl[nd + 1:]
    hs = float(np.median([b[3] for b in digits]))
    small = lambda b: b[3] < 0.55 * hs
    comma = rest.pop(0) if small(rest[0]) else None
    mark = rest.pop() if small(rest[-1]) else None
    if len(rest) != 2 or any(small(b) for b in rest) or G[3] > 0.85 * hs or G[1] > digits[0][1] + 0.3 * hs:
        return []
    digits = digits + rest
    if any(not 0.2 < b[2] / b[3] < 1.1 for b in digits):
        return []
    bottom = float(np.median([b[1] + b[3] for b in digits]))
    seq = list(zip(digits[:nd] + [G] + rest, list(text[:nd]) + ["g"] + list(text[nd + 1:])))
    if comma:
        seq.append((comma, "comma"))
    if mark:
        seq.append((mark, "mark"))
    out = []
    for (x, y, w, h), c in seq:
        out.append((c, g[max(0, y - 1):y + h + 1, max(0, x - 1):x + w + 1].copy(), (y + h - bottom) / hs, hs))
    return out


def make_bank(items):
    """items: [(g, chain, text, axis)] from verified training crops -> {char: [records]}."""
    bank = {}
    for g, chain, text, axis in items:
        for c, im, dy, hs in cut_glyphs(g, chain, text, axis):
            bank.setdefault(c, []).append((im, dy, hs))
    return bank


def _place(canvas, rec, hd, x, base, rng):
    im, dy, hs = rec
    s = hd / hs
    gi = np.array(Image.fromarray(im).resize((max(1, round(im.shape[1] * s)), max(1, round(im.shape[0] * s))), Image.BILINEAR)).astype(np.float32)
    bg = np.percentile(gi, 90)
    gi = np.clip(gi - bg + 235.0, 0, 255)
    top = int(round(base + dy * hd - gi.shape[0]))
    top = max(0, top)
    hh, ww = min(gi.shape[0], canvas.shape[0] - top), min(gi.shape[1], canvas.shape[1] - x)
    if hh <= 0 or ww <= 0:
        return x
    canvas[top:top + hh, x:x + ww] = np.minimum(canvas[top:top + hh, x:x + ww], gi[:hh, :ww])
    return x + ww


def compose(rng, text, bank, plain=False):
    """One synthetic label line as the model sees it (uint8 H x W), or None when the bank lacks a glyph."""
    hd = rng.uniform(16, 46)
    parts = [[]]
    if plain:
        seq = list(text)
    else:
        seq = []
        for c in text:
            seq.append(c)
            if c == "g" and len(text) > text.index("g") + 1:
                seq.append("comma")
        if len(text) > text.index("g") + 1:
            seq.append("mark")
    stacked = (not plain) and "comma" in seq and rng.random() < 0.3
    lines = [seq]
    if stacked:
        k = seq.index("comma") + 1
        lines = [seq[:k], seq[k:]]
    canvas_w = int(sum(hd * 1.2 for _ in seq) + 4 * hd)
    outs = []
    paper = rng.uniform(205, 245)
    for line in lines:
        canvas = np.full((int(2.4 * hd), canvas_w), paper, np.float32)
        x, base = int(hd * 0.5), 1.6 * hd
        ink_x0, ink_x1 = x, x
        for c in line:
            if c not in bank:
                return None
            x = _place(canvas, rng.choice(bank[c]), hd, x, base, rng) + int(rng.uniform(0.0, 0.18) * hd)
        ink = canvas < paper - 25
        ys, xs = np.where(ink)
        if len(xs) == 0:
            return None
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        p = max(4, int((y1 - y0) * 0.3))
        a = canvas[max(0, y0 - p):y1 + p, max(0, x0 - p):x1 + p]
        outs.append(a)
    if plain and rng.random() < 0.5:  # grid numbers are often lighter print
        a = rng.uniform(0.0, 0.5)
        outs = [paper - (paper - o) * (1 - a) for o in outs]
    sig = rng.uniform(0.0, 4.0)
    res = []
    for a in outs:
        a = np.clip(a + np.random.RandomState(rng.randrange(1 << 30)).normal(0, sig, a.shape), 0, 255).astype(np.uint8)
        im = Image.fromarray(a)
        res.append(np.array(im.resize((max(1, round(im.width * H / im.height)), H), Image.BILINEAR)))
        res.append(np.full((H, 6), 255, np.uint8))
    return fit(np.concatenate(res[:-1], axis=1))


def random_label(rng):
    axis = rng.choice(["longitude", "latitude"])
    n, lo, hi = WHOLE[axis]
    w = rng.randint(lo, hi)
    if rng.random() < 0.08:
        return f"{w}g"
    return f"{w}g{rng.randint(0, 9)}0"


def random_plain(rng):
    return "".join(rng.choice("0123456789") for _ in range(rng.choice([2, 3, 3, 4])))


def synth_batch(rng, bank, n):
    out = []
    while len(out) < n:
        plain = rng.random() < 0.3
        t = random_plain(rng) if plain else random_label(rng)
        im = compose(rng, t, bank, plain)
        if im is not None:
            out.append(("syn", im, t))
    return out


# ---- data --------------------------------------------------------------------------------------------------
def real_examples(tess, extend=False, pseudo=()):
    """(map_id, image, text) real label crops; (map_id, image, '') no-chain crops; plus counts."""
    lab, empt, stat = [], [], {"crops": 0, "no_chain": 0, "kept": 0, "dropped": 0, "whole": 0}
    bank_items = []
    for e in tess:
        stat["crops"] += 1
        g = np.array(Image.open(e["crop"]).convert("L"))
        if not e["chains"]:
            stat["no_chain"] += 1
            empt.append((e["map_id"], whole_crop(g), ""))
            continue
        a = attribute(e)
        if a is None:
            stat["dropped"] += 1
            continue
        i, text = a
        ch = chain_of(e, i)
        if extend:  # v2.1: the region holds every glyph (Tesseract read a wider region, so the attribution stands)
            from tick_nn_v2 import extend_chain
            ch = extend_chain(ch, tick_locate.blobs(g))
        stat["kept"] += 1
        stat["whole"] += text.endswith("g")
        lab.append((e["map_id"], label_region(g, ch), text))
        if not is_val(e["map_id"]):
            bank_items.append((g, ch, text, e["axis"]))
    from tick_nn_v2 import extend_chain
    stat["pseudo"] = 0
    for p in pseudo:  # v2.1 round 2: v2's own confident reads on crops Tesseract could not read (training sheets only)
        g = np.array(Image.open(p["crop"]).convert("L"))
        ch = [tuple(b) for b in p["chain"]]
        lab.append((p["map_id"], label_region(g, ch), p["text"]))
        stat["pseudo"] += 1
        if not is_val(p["map_id"]):
            bank_items.append((g, ch, p["text"], p["axis"]))
    return lab, empt, bank_items, stat


def evaluate(net, data):
    net.eval()
    ok = 0
    with torch.no_grad():
        for i in range(0, len(data), 64):
            chunk = data[i:i + 64]
            lp = net(torch.stack([tensor(im) for _, im, _ in chunk]))
            ok += sum(decode(lp[:, k])[0] == t for k, (_, _, t) in enumerate(chunk))
    return ok / max(1, len(data))


def main():
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    tess = json.loads(Path(sys.argv[2]).read_text())
    epochs = int(sys.argv[3]) if len(sys.argv) > 3 else 60
    sub = int(sys.argv[4]) if len(sys.argv) > 4 else 0  # smoke: use only this many crops
    if sub:
        tess = tess[::max(1, len(tess) // sub)]
    random.seed(SEED); np.random.seed(SEED); torch.manual_seed(SEED); torch.set_num_threads(6)
    assert not (test_sheets() & {e["map_id"] for e in tess}), "test sheet in training data"
    import os
    pseudo = json.loads(Path(os.environ["PSEUDO"]).read_text()) if os.environ.get("PSEUDO") else []
    lab, empt, bank_items, stat = real_examples(tess, extend=bool(os.environ.get("V21")), pseudo=pseudo)
    train = [e for e in lab if not is_val(e[0])]
    val = [e for e in lab if is_val(e[0])]
    val_empty = [e for e in empt if is_val(e[0])]
    tr_empty = [e for e in empt if not is_val(e[0])]
    random.shuffle(tr_empty)
    keep_empty = tr_empty[:int(0.07 * len(train))]  # with 3% blanked batches: under 10% empty
    bank = make_bank(bank_items)
    print(f"tesseract-clean crops {stat['kept']} of {stat['crops']} ({stat['whole']} whole-grade form), "
          f"no chain {stat['no_chain']}, no read {stat['dropped']}; train {len(train)} val {len(val)} (sheets "
          f"{len({e[0] for e in train})}/{len({e[0] for e in val})}); empty kept {len(keep_empty)} of {len(tr_empty)}; "
          f"glyph bank {{{', '.join(f'{k}:{len(v)}' for k, v in sorted(bank.items()))}}}", flush=True)
    rng = random.Random(SEED)
    n_syn = len(train)
    real = train + keep_empty
    net = Net()
    steps = epochs * ((len(real) + n_syn + BATCH - 1) // BATCH)
    opt = torch.optim.AdamW(net.parameters(), 2e-3, weight_decay=1e-4)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, 3e-3, total_steps=steps)
    ctc = torch.nn.CTCLoss(blank=0, zero_infinity=True)
    best, t0 = (-1.0, 0), time.time()
    for ep in range(1, epochs + 1):
        net.train()
        data = real + synth_batch(rng, bank, n_syn)
        random.shuffle(data)
        total = 0.0
        for i in range(0, len(data), BATCH):
            chunk = data[i:i + BATCH]
            x = augment(torch.stack([tensor(im) for _, im, _ in chunk]))
            texts = [t for _, _, t in chunk]
            blank = torch.rand(len(chunk)) < 0.03
            x[blank] = (0.03 * torch.randn_like(x[blank])).clamp(0, 1)
            texts = ["" if blank[k] else t for k, t in enumerate(texts)]
            tgt, lens = encode(texts)
            lp = net(x)
            loss = ctc(lp, tgt, torch.full((len(chunk),), lp.shape[0], dtype=torch.long), lens)
            opt.zero_grad(); loss.backward(); opt.step(); sched.step()
            total += loss.item() * len(chunk)
        acc = evaluate(net, val)
        if acc > best[0]:
            best = (acc, ep)
            torch.save(net.state_dict(), out / "weights.pt")
        if ep % 5 == 0 or ep == 1:
            ab = evaluate(net, val_empty) if val_empty else float("nan")
            print(f"epoch {ep}: loss {total / len(data):.3f}, val label exact {acc:.3f} (best {best[0]:.3f} @ {best[1]}), "
                  f"abstain acc {ab:.3f}, {time.time() - t0:.0f}s", flush=True)
    sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()
    (out / "meta.json").write_text(json.dumps({
        "version": "v2.1" if os.environ.get("V21") else "v2", "pseudo": stat["pseudo"], "pseudo_file": os.environ.get("PSEUDO"), "seed": SEED, "epochs": epochs, "batch": BATCH, "tess": sys.argv[2], "commit": sha,
        "crops_total": stat["crops"], "tesseract_clean": stat["kept"], "whole_form": stat["whole"],
        "no_chain": stat["no_chain"], "dropped_no_read": stat["dropped"],
        "n_train_real": len(train), "n_train_empty": len(keep_empty), "n_synthetic_per_epoch": n_syn,
        "n_val_label": len(val), "n_val_empty": len(val_empty),
        "glyph_bank": {k: len(v) for k, v in bank.items()},
        "best_val_label_exact": best[0], "best_epoch": best[1], "train_seconds": round(time.time() - t0)}, indent=1))
    print(f"done: best val label exact {best[0]:.3f} @ {best[1]}; {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
