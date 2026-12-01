"""Second training round (v2.1 step 4): pseudo-label the training crops Tesseract could not read, with v2's own confident reads.

work/ocr/.venv-train/bin/python pseudo_label_v21.py <weights.pt> <tess-v2.json> <out.json> <tau> <g>   (from the main checkout)

Only training sheets (not validation, never a hand-labelled test sheet) and only crops with no Tesseract attribution.
A crop is kept when some candidates_v21 chain passes the LLR (>= tau) and the guard (>= g) for the tick's own value AND that
chain's free greedy read equals the label text of the form (full or whole-grade) with the higher likelihood. tau and g are the
validation-sheet values from calibrate_nn_v2.py. The chain and text are written out for train_tick_nn_v2.py (PSEUDO=<out.json>)."""
import json
import sys

import numpy as np
import torch
from PIL import Image

from tick_nn import lexicon, load, text_for
from tick_nn_v2 import candidates_v21
from tick_score_v2 import read_lex_v21
from train_tick_nn import is_val
from train_tick_nn_v2 import attribute


def main():
    net = load(sys.argv[1]); tau, g = float(sys.argv[4]), float(sys.argv[5])
    keep, seen, no_chain = [], 0, 0
    for e in json.loads(open(sys.argv[2]).read()):
        if is_val(e["map_id"]) or attribute(e):
            continue
        seen += 1
        im = Image.open(e["crop"])
        arr = np.array(im.convert("L"))
        chains = candidates_v21(arr, e["axis"])
        r = read_lex_v21(im, e["axis"], net)
        lex = lexicon(e["axis"]); t = e["target"]
        idx = [i for i, (v, _, _) in enumerate(lex) if abs(v - t) < 1e-6]
        best = None
        for ch, c in zip(chains, r["chains"]):
            lp = torch.tensor(c["lp"])
            rest = lp.clone(); rest[idx] = float("-inf")
            form = max(idx, key=lambda i: lp[i])
            le = torch.logsumexp(lp[idx], 0).item()
            llr, guard = le - rest.max().item(), le - c["lpfree"]
            if llr >= tau and guard >= g and c["free"] == lex[form][2] and (best is None or llr > best[0]):
                best = (llr, ch, lex[form][2])
        if not chains:
            no_chain += 1
        if best:
            keep.append({"crop": e["crop"], "map_id": e["map_id"], "axis": e["axis"], "target": t, "text": best[2],
                         "chain": [list(b) for b in best[1]], "llr": round(best[0], 2)})
    json.dump(keep, open(sys.argv[3], "w"))
    print(f"unattributed training crops {seen} (no chain {no_chain}); pseudo-labelled {len(keep)} "
          f"({sum(k['text'].endswith('g') for k in keep)} whole-grade form)")


if __name__ == "__main__":
    main()
