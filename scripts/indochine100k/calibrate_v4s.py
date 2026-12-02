"""v4s: v3's thresholds (tau 3, g -1) for ordinary candidates; a separate tau_s, g_s for the joined (stacked) ones.

work/ocr/.venv-train/bin/python calibrate_v4s.py <weights.pt> <out.json> <harvest dir>   (from the main checkout)
Validation sheets only, the same units as calibrate_nn_v2.py (target + negatives, erased copies). Rule, fixed before the
run: among (tau_s, g_s) with no false accept on any unit, the most coverage; ties to the larger tau_s, then g_s."""
import json, random, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.stats import beta
from calibrate_nn import RANGE, val_rows
from tick_nn import load
from tick_nn_v2 import candidates_v2
from tick_score_v2 import masked_v2, pairs
from tick_v3 import enhance_im
from tick_v4 import read_lex_v4

TAU, G = 3.0, -1.0
TAUS = [3, 4, 5, 6, 8, 10, 14, 1e9]  # 1e9: joined candidates never accept (= v3 plus nothing)
GS = [-1.0, -0.5, 0.0]


def flagged(e, v):
    return [(a, b, c["joined"]) for (a, b), c in zip(pairs(e, v, False), e["chains"])]


def acc(ps, ts, gs):
    return any(a >= (ts if j else TAU) and b >= (gs if j else G) for a, b, j in ps)


def main():
    net = load(sys.argv[1]); out = Path(sys.argv[2]); rng = random.Random(20261201)
    items, masked = [], []
    for p, axis, target, mid in val_rows(sys.argv[3:]):
        lo, hi = RANGE[axis]
        neg = [round(target + d, 1) for d in (-0.2, -0.1, 0.1, 0.2) if lo <= target + d <= hi]
        neg += [round(rng.uniform(lo, hi), 1) for _ in range(5)]
        neg = [v for v in neg if abs(v - target) > 0.05]
        im = enhance_im(Image.open(p))
        e = read_lex_v4(im, axis, net, enhance=False)
        items.append((flagged(e, target), [flagged(e, v) for v in neg]))
        if candidates_v2(np.array(im.convert("L")), axis):
            me = read_lex_v4(masked_v2(im, axis), axis, net, enhance=False)
            masked.append([flagged(me, v) for v in [target] + neg])
    n, nm = len(items), len(masked)
    rows = []
    for ts in TAUS:
        for gs in GS:
            cov = sum(acc(pos, ts, gs) for pos, _ in items)
            fa = sum(any(acc(ps, ts, gs) for ps in neg) for _, neg in items)
            fm = sum(any(acc(ps, ts, gs) for ps in m) for m in masked)
            rows.append({"tau_s": ts, "g_s": gs, "coverage": cov / n, "fa_label": fa, "fa_masked": fm,
                         "fa_upper95": float(beta.ppf(0.95, fa + fm + 1, n + nm - fa - fm))})
    ok = [r for r in rows if r["fa_label"] + r["fa_masked"] == 0]
    pick = max(ok, key=lambda r: (r["coverage"], r["tau_s"], r["g_s"]))
    out.write_text(json.dumps({"n": n, "masked": nm, "grid": rows, "picked": pick}, indent=1))
    for r in rows: print(r)
    print("picked:", pick)

main()
