"""Diagnosis checks for the trained tick reader (no fetch, no training).
1. masked validation crops accepted by model 1: does label ink survive the masking?
2. abstain training examples that are fragments of the real label
3. label-only vs abstain validation accuracy of both saved models
4. test errors by whether the value / whole grade was seen in training
Run from the main checkout: PYTHONPATH=<this dir> work/ocr/.venv-train/bin/python diagnose_nn.py <dir with reads-nnlex.json, reads-nnlex2.json>"""
import csv, json, sys, collections, random
from pathlib import Path
import numpy as np, torch
from PIL import Image
import tick_locate
from tick_nn import (candidates, masked, label_region, whole_crop, text_for, load, decode, tensor,
                     read_lex, posterior, lexicon)
from train_tick_nn import test_sheets, is_val
from false_accept import FILES, ROOT

SP = Path(sys.argv[1]); HARV = [Path("work/indochine-100k/tick-harvest"), Path("work/indochine-100k/tick-harvest-all")]
(SP / "masked-acc").mkdir(exist_ok=True)


def rows():
    held, seen = test_sheets(), set()
    for d in HARV:
        for f in sorted(d.glob("attempts*.csv")):
            for r in csv.DictReader(f.open()):
                p = d / "crops" / r["crop"] if r.get("crop") else None
                if p and p.exists() and r["map_id"] not in held and str(p) not in seen:
                    seen.add(str(p)); yield p, r


def overlap(a, b, pad=0):
    return not (a[0] > b[2] + pad or a[2] < b[0] - pad or a[1] > b[3] + pad or a[3] < b[1] - pad)


n1 = net1 = load("work/indochine-100k/tick-nn/weights.pt"); net2 = load("work/indochine-100k/tick-nn2/weights.pt")
frag = collections.Counter(); val = collections.defaultdict(lambda: collections.Counter())
train_vals, train_whole = set(), set()
masked_acc = []
for p, r in rows():
    axis, target = r["axis"], float(r["target"])
    g = np.array(Image.open(p).convert("L")); cands = candidates(g, axis)
    if not is_val(r["map_id"]):
        train_vals.add((axis, round(target, 1))); train_whole.add((axis, int(target + 1e-6)))
    if not cands:
        continue
    ch = cands[0]; bx = tick_locate.box(ch); sb = tick_locate.second_line_box(ch, g)
    # check 2: fragments among negatives
    mg = np.array(masked(Image.fromarray(g), axis).convert("L")); mc = candidates(mg, axis)
    frag["masked crops"] += 1
    if mc:
        mb = tick_locate.box(mc[0])
        if overlap(mb, bx, 4) or (sb and overlap(mb, sb, 4)):
            frag["masked crop: chain read sits on the erased label"] += 1
    pad = bx[3] - bx[1]
    for other in cands[1:]:
        ob = tick_locate.box(other)
        if ob[0] > bx[2] + pad or ob[2] < bx[0] - pad or ob[1] > bx[3] + 2 * pad or ob[3] < bx[1] - pad:
            frag["other-chain negatives"] += 1
            if sb and overlap(ob, sb, 4):
                frag["other-chain negative = the label's second line"] += 1
            elif ob[1] >= bx[3] and ob[1] - bx[3] < 4 * pad and overlap((ob[0], 0, ob[2], 0), (bx[0], 0, bx[2], 0), pad):
                frag["other-chain negative just below the label (likely minutes)"] += 1
    if is_val(r["map_id"]):
        whole = abs(target - round(target)) < 1e-6 and tick_locate.looks_whole_only(ch, g, axis)
        t = text_for(target, whole)
        x = tensor(label_region(g, ch))[None]
        mx = tensor(label_region(mg, mc[0]) if mc else whole_crop(mg))[None]
        for name, net in (("model1", net1), ("model2", net2)):
            with torch.no_grad():
                val[name]["label crops"] += 1; val[name]["label exact"] += decode(net(x)[:, 0])[0] == t
                val[name]["masked crops"] += 1; val[name]["masked empty"] += decode(net(mx)[:, 0])[0] == ""
        # check 1: masked crop accepted by model 1 at the strictest grid point
        e = read_lex(Image.fromarray(mg), axis, net1)
        post, lp = posterior(e, target)
        if post >= 0.995 and lp >= -3:
            k = len(masked_acc); Image.fromarray(g).save(SP / f"masked-acc/{k}-orig.png")
            Image.fromarray(mg).save(SP / f"masked-acc/{k}-masked.png")
            masked_acc.append({"k": k, "crop": str(p), "target": target, "free": [c["free"] for c in e["chains"]]})

print("check 2 (training negatives):", dict(frag))
print("check 3 (validation):", {k: dict(v) for k, v in val.items()})
print("check 1 masked val crops accepted by model 1 at tau .995 floor -3:", len(masked_acc))
for m in masked_acc: print("  ", m)

# check 4: test errors by seen / unseen
lab = [o for f in FILES for o in json.load(open(ROOT / f)) if o["label"] is not None and not o.get("note", "").startswith("label cut")]
for cache, name in ((SP / "reads-nnlex.json", "model1"), (SP / "reads-nnlex2.json", "model2")):
    rd = json.load(open(cache)); c = collections.Counter()
    for o in lab:
        e = rd[o["crop"]]; lex = lexicon(e["axis"]); v = o["label"]
        top = None
        for chn in e["chains"]:
            k = int(np.argmax(chn["lp"]));
            if top is None or chn["lp"][k] > top[0]: top = (chn["lp"][k], lex[k][0])
        right = top is not None and abs(top[1] - v) < 1e-6
        sv = "value seen" if (e["axis"], round(v, 1)) in train_vals else "value unseen"
        sw = "whole seen" if (e["axis"], int(v + 1e-6)) in train_whole else "whole unseen"
        c[(sw, sv, "right" if right else "wrong")] += 1
    print("check 4", name, {" / ".join(k): n for k, n in sorted(c.items())})
