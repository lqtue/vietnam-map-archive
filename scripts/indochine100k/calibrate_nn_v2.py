"""Choose (tau, g) for the v2 scorer on VALIDATION sheets only.

work/ocr/.venv-train/bin/python calibrate_nn_v2.py <weights.pt> <out.json> <harvest dir> [...]   (from the main checkout)

Same validation crops as calibrate_nn.py (hash split, never a hand-labelled test sheet). Positive = the target. Negatives =
neighbours +-0.1, +-0.2 and 5 seeded other values. Masked crops (label whitened by masked_v2, only if masked_v2 passed the
by-eye check in the ledger) are extra units that must accept nothing: target, neighbours and others all count as negatives.
Rule, fixed before the run: among grid points with an observed false-accept rate <= 1% over all units (label crops with
negatives + masked crops), take the most coverage (positives accepted / validation crops); ties go to the larger tau, then g.
The one-sided 95% Clopper-Pearson upper bound is reported with it."""
import json
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.stats import beta

from calibrate_nn import RANGE, val_rows
from tick_nn import load
from tick_nn_v2 import candidates_v2
import os
from tick_score_v2 import masked_v2, pairs, read_lex_v2, read_lex_v21
READ = read_lex_v21 if os.environ.get("V21") else read_lex_v2  # V21=1: candidates_v21 chains
if os.environ.get("V4"):  # v4: stacked-label line joining; ENHANCE=1 is applied here, so v4 must not enhance again
    from tick_v4 import read_lex_v4
    READ = lambda im, axis, net: read_lex_v4(im, axis, net, enhance=False)
WHOLE = not os.environ.get("NOWHOLE")  # NOWHOLE=1: v2w, the expected value counts only in its full form

TAUS = [0, 0.5, 1, 1.5, 2, 2.5, 3, 4, 6, 8, 10, 14]  # v2 grid plus 1.5, 2.5
GS = [-30, -15, -10, -6, -4, -3, -2, -1, -0.5, -0.2, -0.1, 0, 0.1, 0.3]  # v2 grid ended at -0.2; v2.1 adds both sides of it


def main():
    net = load(sys.argv[1]); out = Path(sys.argv[2])
    rng = random.Random(20261201)
    items, masked = [], []
    for p, axis, target, mid in val_rows(sys.argv[3:]):
        lo, hi = RANGE[axis]
        neg = [round(target + d, 1) for d in (-0.2, -0.1, 0.1, 0.2) if lo <= target + d <= hi]
        neg += [round(rng.uniform(lo, hi), 1) for _ in range(5)]
        neg = [v for v in neg if abs(v - target) > 0.05]
        im = Image.open(p)
        if os.environ.get("ENHANCE"):  # v3: label and erased copies both cut from the enhanced crop
            from tick_v3 import enhance_im
            im = enhance_im(im)
        e = READ(im, axis, net)
        items.append(([pairs(e, target, WHOLE)], [pairs(e, v, WHOLE) for v in neg], mid))
        if candidates_v2(np.array(im.convert("L")), axis):
            me = READ(masked_v2(im, axis), axis, net)
            masked.append([pairs(me, v, WHOLE) for v in [target] + neg])
    n, nm = len(items), len(masked)
    acc = lambda ps, tau, g: any(a >= tau and b >= g for a, b in ps)
    rows = []
    for tau in TAUS:
        for g in GS:
            cov = sum(acc(pos[0], tau, g) for pos, _, _ in items)
            fa = sum(any(acc(ps, tau, g) for ps in neg) for _, neg, _ in items)
            fm = sum(any(acc(ps, tau, g) for ps in m) for m in masked)
            u = n + nm
            ub = beta.ppf(0.95, fa + fm + 1, u - fa - fm) if fa + fm < u else 1.0
            rows.append({"tau": tau, "g": g, "coverage": cov / n, "fa_label_crops": fa, "fa_masked_crops": fm,
                         "fa_rate": (fa + fm) / u, "fa_upper95": ub})
    # MAX_UPPER=0.01 (v2w): the stricter rule, 95% upper bound <= 1% instead of observed rate <= 1%; the test gate
    # allows about 1 false accept in 300, so the observed-rate rule is too loose for it
    # ZERO_FA=1 (v3): only grid points with no false accept on validation; the gate-2 errors were single digit
    # misreads that a wider margin removes, and the test allows about 1 in 300
    if os.environ.get("ZERO_FA"):
        ok = [r for r in rows if r["fa_label_crops"] + r["fa_masked_crops"] == 0]
    else:
        ok = ([r for r in rows if r["fa_upper95"] <= float(os.environ["MAX_UPPER"])] if os.environ.get("MAX_UPPER")
              else [r for r in rows if r["fa_rate"] <= 0.01])
    pick = max(ok, key=lambda r: (r["coverage"], r["tau"], r["g"])) if ok else None
    out.write_text(json.dumps({"n_val_crops": n, "n_masked_crops": nm, "n_val_sheets": len({i[2] for i in items}),
                               "grid": rows, "picked": pick}, indent=1))
    print(f"validation crops {n} ({len({i[2] for i in items})} sheets), masked units {nm}")
    for r in rows:
        if r["fa_rate"] <= 0.03:
            print(r)
    print("picked:", pick)


if __name__ == "__main__":
    main()
