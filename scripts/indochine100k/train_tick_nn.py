"""Train the CRNN tick reader (tick_nn.py) on harvest crops, labels from the expected tick value.

work/ocr/.venv-train/bin/python train_tick_nn.py <out dir> <harvest dir> [<harvest dir> ...]

A harvest dir holds crops/ and attempts*.csv (map_id, axis, target, crop). Never trained on: any sheet
that has a hand-labelled crop (work/indochine-100k/tick-labels-sample60*.json) - that is the test set.
The rest of the sheets are split into train and validation by a hash of the sheet id. Label rules:
 - a glyph chain found: text from the target ("114g70"); whole-grade form ("114g") when the target
   is a whole grade and the chain has no minute digits and no second line;
 - abstain examples (empty label): the same crop with its label chain whitened (half of the crops),
   and other glyph chains in the crop that do not overlap the label (grid numbers like 340);
 - no chain found: empty label (the model learns to abstain), fed the whole crop squeezed to a line;
 - 5% of batches are blanked on purpose, also with an empty label.
Seeded, CPU only. Writes weights.pt and meta.json (counts, seed, best epoch, commit) to <out dir>.
"""
import csv
import hashlib
import json
import random
import subprocess
import sys
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image

import tick_locate
from tick_nn import VOCAB, Net, candidates, decode, label_region, masked, tensor, text_for, whole_crop

SEED, EPOCHS, BATCH = 20261201, 120, 32
random.seed(SEED)
ROOT = Path(__file__).resolve().parents[2]
LABEL_FILES = [ROOT / f"work/indochine-100k/tick-labels-sample60{s}.json" for s in ("", "b", "c", "d")]


def test_sheets():
    return {o["crop"][:36] for f in LABEL_FILES for o in json.loads(f.read_text())}


def examples(harvests):
    held = test_sheets()
    out, seen = [], set()
    for d in map(Path, harvests):
        for f in sorted(d.glob("attempts*.csv")):
            for r in csv.DictReader(f.open()):
                p = d / "crops" / r["crop"] if r.get("crop") else None
                if p is None or not p.exists() or r["map_id"] in held or str(p) in seen:
                    continue
                seen.add(str(p))
                g = np.array(Image.open(p).convert("L"))
                axis, target = r["axis"], float(r["target"])
                cands = candidates(g, axis)
                if cands:
                    ch = cands[0]
                    whole = abs(target - round(target)) < 1e-6 and tick_locate.looks_whole_only(ch, g, axis)
                    out.append((r["map_id"], label_region(g, ch), text_for(target, whole)))
                    # abstain examples: the same crop with the label erased, and other text in the crop
                    if random.random() < 0.5:
                        mg = np.array(masked(Image.fromarray(g), axis).convert("L"))
                        mc = candidates(mg, axis)
                        out.append((r["map_id"], label_region(mg, mc[0]) if mc else whole_crop(mg), ""))
                    bx = tick_locate.box(ch)
                    pad = bx[3] - bx[1]
                    for other in cands[1:]:
                        ob = tick_locate.box(other)
                        if ob[0] > bx[2] + pad or ob[2] < bx[0] - pad or ob[1] > bx[3] + 2 * pad or ob[3] < bx[1] - pad:
                            out.append((r["map_id"], label_region(g, other), ""))
                else:
                    out.append((r["map_id"], whole_crop(g), ""))
    return out


def is_val(map_id):
    return int(hashlib.md5(map_id.encode()).hexdigest()[:8], 16) % 7 == 0


def augment(x):
    b = x.shape[0]
    sx, sy = torch.empty(b).uniform_(0.88, 1.12), torch.empty(b).uniform_(0.88, 1.12)
    rot = torch.empty(b).uniform_(-0.04, 0.04)
    tx, ty = torch.empty(b).uniform_(-0.05, 0.05), torch.empty(b).uniform_(-0.08, 0.08)
    theta = torch.stack([torch.stack([sx * rot.cos(), -sx * rot.sin(), tx], 1),
                         torch.stack([sy * rot.sin(), sy * rot.cos(), ty], 1)], 1)
    x = F.grid_sample(x, F.affine_grid(theta, x.shape, align_corners=False), align_corners=False)
    x = x * torch.empty(b, 1, 1, 1).uniform_(0.7, 1.2) + torch.empty(b, 1, 1, 1).uniform_(-0.05, 0.1)
    blur = torch.rand(b) < 0.3
    if blur.any():
        x[blur] = F.avg_pool2d(x[blur], 3, 1, 1)
    return (x + 0.03 * torch.randn_like(x)).clamp(0, 1)


def encode(texts):
    flat = [VOCAB.index(c) + 1 for t in texts for c in t]
    return torch.tensor(flat, dtype=torch.long), torch.tensor([len(t) for t in texts], dtype=torch.long)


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
    random.seed(SEED); np.random.seed(SEED); torch.manual_seed(SEED); torch.set_num_threads(4)
    data = examples(sys.argv[2:])
    train = [e for e in data if not is_val(e[0])]
    val = [e for e in data if is_val(e[0])]
    n_blank = sum(1 for _, _, t in train if not t)
    print(f"examples {len(data)}: train {len(train)} ({n_blank} blank), val {len(val)}; "
          f"sheets train {len({e[0] for e in train})} val {len({e[0] for e in val})}", flush=True)
    net = Net()
    opt = torch.optim.AdamW(net.parameters(), 2e-3, weight_decay=1e-4)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, 3e-3, total_steps=EPOCHS * ((len(train) + BATCH - 1) // BATCH))
    ctc = torch.nn.CTCLoss(blank=0, zero_infinity=True)
    best = (-1.0, 0)
    for ep in range(1, EPOCHS + 1):
        net.train()
        random.shuffle(train)
        total = 0.0
        for i in range(0, len(train), BATCH):
            chunk = train[i:i + BATCH]
            x = augment(torch.stack([tensor(im) for _, im, _ in chunk]))
            texts = [t for _, _, t in chunk]
            blank = torch.rand(len(chunk)) < 0.05  # blanked on purpose: abstain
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
        if ep % 10 == 0 or ep == 1:
            print(f"epoch {ep}: train loss {total / len(train):.3f}, val exact {acc:.3f} (best {best[0]:.3f} @ {best[1]})", flush=True)
    sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()
    (out / "meta.json").write_text(json.dumps({
        "seed": SEED, "epochs": EPOCHS, "batch": BATCH, "harvests": sys.argv[2:], "commit": sha,
        "n_train": len(train), "n_val": len(val), "n_blank_train": n_blank,
        "best_val_exact": best[0], "best_epoch": best[1],
        "held_out_test_sheets": len(test_sheets())}, indent=1))
    print(f"done: best val exact {best[0]:.3f} at epoch {best[1]}; weights in {out}", flush=True)


if __name__ == "__main__":
    main()
