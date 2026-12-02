"""Sort every labelled test crop by outcome for the two trained-reader caches (see the ledger row "error breakdown").
PYTHONPATH=. work/ocr/.venv-train/bin/python breakdown_nn.py <reads-first.json> <reads-retrain.json>   (caches from false_accept.py, READER=nnlex)"""
import json, sys, collections
import numpy as np
from false_accept import FILES, ROOT
from tick_nn import lexicon, text_for
import torch
lab = [o for f in FILES for o in json.load(open(ROOT / f)) if not o.get("note", "").startswith("label cut")]
def run(cache, tau, name):
    r = json.load(open(cache)); c = collections.Counter(); ex = collections.defaultdict(list)
    nl = collections.Counter()
    for o in lab:
        e = r[o["crop"]]; lex = lexicon(e["axis"])
        best = None  # chain whose top-1 posterior is highest
        for ch in e["chains"]:
            lp = torch.tensor(ch["lp"]); post = torch.softmax(lp, 0); k = int(post.argmax())
            if best is None or post[k] > best[0]: best = (float(post[k]), k, ch)
        if o["label"] is None:
            if best and best[0] >= tau: nl["confident read on a no-label crop"] += 1
            else: nl["abstained or unsure"] += 1
            continue
        if best is None: c["1 no chain found"] += 1; ex["1 no chain found"].append(o["i"]); continue
        post, k, ch = best; v, form, text = lex[k]
        truth = text_for(o["label"]); whole_form = abs(o["label"] - round(o["label"])) < 1e-6
        right = abs(v - o["label"]) < 1e-6
        anychain = any(abs(lexicon(e["axis"])[int(np.argmax(c2["lp"]))][0] - o["label"]) < 1e-6 for c2 in e["chains"])
        if right and post >= tau: key = "0 accepted correct"
        elif right: key = "2 read right, below threshold"
        elif not text: key = "3 empty"
        else:
            tw, vw = truth[:truth.index("g")], text[:text.index("g")]
            tm, vm = truth[truth.index("g") + 1:], text[text.index("g") + 1:]
            if tw != vw and tm != vm and tm and vm: key = "4 wrong whole and minutes"
            elif tw != vw: key = "4 wrong whole-grade digits"
            elif tm != vm: key = "4 wrong minute digit" + (" (whole/full form)" if (not tm or not vm) else "")
            else: key = "4 other"
            key += " (a candidate chain had it right)" if anychain else ""
        c[key] += 1; ex[key].append(o["i"])
    print(f"== {name} (tau {tau}), {sum(c.values())} labelled crops")
    for k in sorted(c): print(f"  {c[k]:4d}  {k}  e.g. {ex[k][:5]}")
    print("  no-label crops:", dict(nl))
run(sys.argv[1], 0.8, "first run")
run(sys.argv[2], 0.995, "abstain retrain")
