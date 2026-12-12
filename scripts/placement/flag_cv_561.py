#!/usr/bin/env python3
"""Nested cross-validation of the flagger cut-offs (S10, S11b, S12). Rule: PLAN-100k.md 'Tuning without overfitting'.
Writes work/indochine-100k/flag-cv-561.json."""
import json, sys, contextlib, io, itertools
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
with contextlib.redirect_stdout(io.StringIO()):
    import flag3_561 as F3
names, up = F3.names, F3.up
base = {s: [x for x in F3.F2.sig[s]] for s in F3.sig}                 # run-2 signals: S3, S6, S7, S8, S9 (no cut-offs here)
G = F3.G                                                                # sid -> (opp, px height/width)
trial = {s["sheet"]: s for s in json.loads(Path("work/indochine-100k/grid-trial-561-refined.json").read_text())["sheets"]}
def fk(sid):
    f = trial[sid]["frame_km"]; f = f if isinstance(f, list) else eval(f)
    return (f[3] - f[2]) / (f[1] - f[0])
A = json.loads(Path("/Users/airm1/Work/Projects/vietnam-map-archive/work/indochine-100k/tick-v3-all/accepts.json").read_text())
ax = defaultdict(lambda: defaultdict(lambda: [0, 0]))
for v in A.values():
    c = ax[v["map_id"]][v["axis"]]; c[1] += 1; c[0] += bool(v["accepted"])
def failed_ticks(sid):          # tested ticks on an axis with 0 accepted while the other axis has >= 1 accepted
    d = ax.get(sid, {}); best = 0
    for a, b in (("longitude", "latitude"), ("latitude", "longitude")):
        if d.get(a, [0, 0])[0] == 0 and d.get(b, [0, 0])[0] >= 1: best = max(best, d.get(a, [0, 0])[1])
    return best
S = sorted(F3.sig); y = np.array([names[s] in F3.harm for s in S])
opp = np.array([G[s][0] for s in S]); ratio = np.array([G[s][1] / fk(s) for s in S])
std = np.array([abs(fk(s) - 50 / 37.5) < 1e-6 for s in S]); ft = np.array([failed_ticks(s) for s in S])
b0 = np.array([bool(base[s]) for s in S])
GRID = list(itertools.product(np.round(np.arange(.0030, .00801, .0005), 5), [.005, .0075, .01, .0125, .015, .02], [1, 2, 3]))
def flags(idx, c, k):
    o, sh, m = c
    return b0[idx] | (opp[idx] > o) | (np.abs(ratio[idx] / k - 1) > sh) | (ft[idx] >= m)
def choose(tr):
    k = float(np.median(ratio[tr][std[tr]])); best = None
    for c in GRID:
        f = flags(tr, c, k); h = int((f & y[tr]).sum()); fp = int((f & ~y[tr]).sum()); share = fp / max(1, (~y[tr]).sum())
        if share > .05: continue
        key = (h, -fp, c[0], c[1], c[2])
        if best is None or key > best[0]: best = (key, c)
    return best[1], k
res, chosen = [], Counter()
for i in range(20):
    rng = np.random.default_rng(20261212 + i); fold = np.empty(len(S), int)
    for cls in (True, False):
        ids = np.flatnonzero(y == cls); rng.shuffle(ids); fold[ids] = np.arange(len(ids)) % 5
    H = FP = 0
    for f in range(5):
        tr, te = np.flatnonzero(fold != f), np.flatnonzero(fold == f)
        c, k = choose(tr); chosen[c] += 1
        fl = flags(te, c, k); H += int((fl & y[te]).sum()); FP += int((fl & ~y[te]).sum())
    res.append((H, FP))
nh, nn = int(y.sum()), int((~y).sum())
Hs = np.array([r[0] for r in res]); Fs = np.array([r[1] for r in res])
insample = flags(np.arange(len(S)), (.0045, .01, 2), float(np.median(ratio[std])))
out = {"sheets": len(S), "harm": nh, "other": nn,
       "in_sample_run6": {"harm_caught": int((insample & y).sum()), "false_flags": int((insample & ~y).sum())},
       "held_out": {"harm_caught_median": float(np.median(Hs)), "harm_caught_range": [int(Hs.min()), int(Hs.max())],
                    "catch_rate": round(float(np.median(Hs)) / nh, 3),
                    "false_flags_median": float(np.median(Fs)), "false_flags_range": [int(Fs.min()), int(Fs.max())],
                    "false_share": round(float(np.median(Fs)) / nn, 3), "false_share_upper95": round(up(int(np.median(Fs)), nn), 3)},
       "chosen_cutoffs_top5": [[list(map(float, c[:2])) + [c[2]], n] for c, n in chosen.most_common(5)]}
out["verdict"] = "overfit: replace cut-offs" if out["held_out"]["catch_rate"] < .86 or out["held_out"]["false_share"] > .10 else "run 6 holds under CV"
Path("work/indochine-100k/flag-cv-561.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
