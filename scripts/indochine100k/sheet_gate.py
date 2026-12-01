"""Score the sheet-level gate (docs/research/tick-sheet-gate.md) on the series-561 run. Local, no reader call.

python3 sheet_gate.py work/indochine-100k/tick-v3-all   (from the main checkout; needs entries.json and accepts.json)
Writes <dir>/sheet-gate.json and prints the report."""
import json, math, sys
from scipy.stats import beta, binom
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from tick_score_v2 import accept_v2

D = Path(sys.argv[1])
ent = json.loads((D / "entries.json").read_text())
meta = json.loads((D / "accepts.json").read_text())
SHIFTS = [round(s * k / 10, 1) for k in range(1, 11) for s in (1, -1)]
N_HYP, N_SHEETS = len(SHIFTS), 348
EPS = 1 / N_SHEETS


def acc(e, v):
    return bool(accept_v2(e, v, 3.0, -1.0, whole=False))


def binom_sf(n, p, k):  # P[Binomial(n, p) >= k]
    return float(binom.sf(k - 1, n, p)) if k > 0 else 1.0


def cp_upper(x, n, a=0.05):  # one-sided Clopper-Pearson upper bound
    return 1.0 if x >= n else float(beta.ppf(1 - a, x + 1, n - x))


# units: (map, axis, value) -> list of crop names (copies on opposite edges)
units = defaultdict(list)
group = {}
for c, m in meta.items():
    if c in ent:
        units[(m["map_id"], m["axis"], round(m["target"], 1))].append(c)
        group[m["map_id"]] = m["group"]
by_axis = defaultdict(list)
for (mid, ax, v), cs in units.items():
    by_axis[(mid, ax)].append((v, cs))


def confirmed(cs, v):
    return any(acc(ent[c], v) for c in cs)


# p0 on test units, pooled over shifts, and per shift
trials = hits = 0
per = {d: [0, 0] for d in SHIFTS}
for (mid, ax, v), cs in units.items():
    if group[mid] != "test":
        continue
    for d in SHIFTS:
        h = confirmed(cs, round(v + d, 1))
        trials += 1; hits += h; per[d][0] += 1; per[d][1] += h
p0 = cp_upper(hits, trials)
worst = max(SHIFTS, key=lambda d: (per[d][1], d))

# independence: units with two copies, test sheets
pairs = [cs for (mid, ax, v), cs in units.items() if group[mid] == "test" and len(cs) == 2]
agree = {"both": 0, "one": 0, "none": 0}
for cs in pairs:
    v = round(meta[cs[0]]["target"], 1)
    a, b = acc(ent[cs[0]], v), acc(ent[cs[1]], v)
    agree["both" if a and b else "one" if a or b else "none"] += 1
sh_first = sh_both = 0
for cs in pairs:
    v = round(meta[cs[0]]["target"], 1)
    for d in SHIFTS:
        a, b = acc(ent[cs[0]], round(v + d, 1)), acc(ent[cs[1]], round(v + d, 1))
        sh_first += a or b; sh_both += a and b


def axis_ok(vals, d):
    n = len(vals)
    k = sum(confirmed(cs, round(v + d, 1)) for v, cs in vals)
    return N_HYP * binom_sf(n, p0, k) <= EPS / 2, n, k


out = {"p0_hits": hits, "p0_trials": trials, "p0_upper95": p0, "worst_shift": worst, "per_shift": per,
       "pairs": len(pairs), "pair_agreement_true": agree, "pair_shifted_any": sh_first, "pair_shifted_both": sh_both}
placed = defaultdict(int); old = defaultdict(int); shifted_ok = defaultdict(int); shifted_any = defaultdict(set)
sheets = {mid for mid, _ in by_axis}
for mid in sheets:
    g = group[mid]
    ok = [axis_ok(by_axis.get((mid, ax), []), 0.0) for ax in ("longitude", "latitude")]
    placed[g] += all(o[0] for o in ok)
    old[g] += all(o[2] >= 2 for o in ok)
    for ax in ("longitude", "latitude"):
        for d in SHIFTS:
            if axis_ok(by_axis.get((mid, ax), []), d)[0]:
                shifted_ok[g] += 1; shifted_any[g].add(mid)
out.update({"sheets": {g: sum(group[m] == g for m in sheets) for g in ("test", "train_val")},
            "placed_rule": dict(placed), "placed_old_2_per_axis": dict(old),
            "shifted_axis_confirmed": dict(shifted_ok),
            "sheets_with_shift_confirmed": {g: len(s) for g, s in shifted_any.items()},
            "model_free_upper95_test": cp_upper(len(shifted_any.get("test", ())), out_n := sum(group[m] == "test" for m in sheets)),
            "eps": EPS, "n_hyp": N_HYP})
(D / "sheet-gate.json").write_text(json.dumps(out, indent=1))
print(json.dumps({k: v for k, v in out.items() if k != "per_shift"}, indent=1))
print("per shift (trials, hits):", {d: tuple(v) for d, v in per.items() if v[1]})
