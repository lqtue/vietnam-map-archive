"""Choose the accept threshold (tau, floor) for the lexicon-scored NN reader on VALIDATION sheets.

work/ocr/.venv-train/bin/python calibrate_nn.py <weights.pt> <out.json> <harvest dir> [<harvest dir> ...]

Validation sheets are the hash-split sheets train_tick_nn.py never trained on (never the hand-labelled
test sheets). Each validation crop is scored once (read_lex). Positive = the expected tick (target).
Negatives = neighbour ticks +-0.1, +-0.2 and 5 seeded other values on the axis. For every (tau, floor)
on a fixed grid we report coverage (positives accepted) and false-accept crops (crops where any
negative would be accepted), with the one-sided 95% Clopper-Pearson upper bound.
Rule, fixed in the ledger before running: among grid points with an observed false-accept rate <= 1%
on the validation crops, take the one with the most coverage; the grid has 56 points, so the bound
is reported, not trusted alone. Target-as-label means a crop with no printed label counts as
uncovered, which only lowers coverage."""
import csv
import json
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.stats import beta

import tick_locate
from tick_nn import candidates, load, posterior, read_lex
from train_tick_nn import is_val, test_sheets

TAUS = [0.5, 0.7, 0.8, 0.9, 0.95, 0.98, 0.99, 0.995]
FLOORS = [-30, -15, -10, -8, -6, -4, -3]
RANGE = {"longitude": (100.0, 130.9), "latitude": (10.0, 27.9)}


def val_rows(harvests):
    held, seen = test_sheets(), set()
    for d in map(Path, harvests):
        for f in sorted(d.glob("attempts*.csv")):
            for r in csv.DictReader(f.open()):
                p = d / "crops" / r["crop"] if r.get("crop") else None
                if p and p.exists() and r["map_id"] not in held and is_val(r["map_id"]) and str(p) not in seen:
                    seen.add(str(p))
                    yield p, r["axis"], float(r["target"]), r["map_id"]


def acc2(e, v, tau, fl):
    post, lp = posterior(e, v)
    return post >= tau and lp >= fl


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


def main():
    net = load(sys.argv[1]); out = Path(sys.argv[2])
    rng = random.Random(20261201)
    items, blank = [], []
    for p, axis, target, mid in val_rows(sys.argv[3:]):
        lo, hi = RANGE[axis]
        neg = [round(target + d, 1) for d in (-0.2, -0.1, 0.1, 0.2) if lo <= target + d <= hi]
        neg += [round(rng.uniform(lo, hi), 1) for _ in range(5)]
        neg = [v for v in neg if abs(v - target) > 0.05]
        im = Image.open(p)
        items.append((read_lex(im, axis, net), target, neg, mid))
        if candidates(np.array(im.convert("L")), axis):
            blank.append((read_lex(masked(im, axis), axis, net), target, neg))
    n = len(items)
    rows = []
    for tau in TAUS:
        for fl in FLOORS:
            ok = fa = 0
            for e, t, neg, _ in items:
                def acc(v):
                    post, lp = posterior(e, v)
                    return post >= tau and lp >= fl
                ok += acc(t)
                fa += any(acc(v) for v in neg)
            mk = sum(any(acc2(e, v, tau, fl) for v in [t] + neg) for e, t, neg in blank)
            ub = beta.ppf(0.95, fa + 1, n - fa) if fa < n else 1.0
            rows.append({"tau": tau, "floor": fl, "coverage": ok / n, "false_accept_crops": fa,
                         "false_accept_rate": fa / n, "fa_upper95": ub, "masked_accepted": mk})
    ok_rows = [r for r in rows if r["false_accept_rate"] <= 0.01 and r["masked_accepted"] == 0]
    pick = max(ok_rows, key=lambda r: (r["coverage"], r["tau"])) if ok_rows else None
    out.write_text(json.dumps({"n_val_crops": n, "n_val_sheets": len({i[3] for i in items}),
                               "grid": rows, "picked": pick}, indent=1))
    print(f"validation crops {n} on {len({i[3] for i in items})} sheets")
    for r in rows:
        if r["false_accept_rate"] <= 0.03:
            print(f"tau {r['tau']} floor {r['floor']}: coverage {r['coverage']:.3f}, false-accept crops "
                  f"{r['false_accept_crops']} ({r['false_accept_rate']:.3f}, 95% upper {r['fa_upper95']:.3f}), "
                  f"masked crops accepted {r['masked_accepted']} of {len(blank)}")
    print("picked:", pick)


if __name__ == "__main__":
    main()
