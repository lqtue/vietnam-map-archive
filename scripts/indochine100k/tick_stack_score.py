"""Score stack-reads.json against a checked label file. python3 <this> <set dir> <labels json> [nojoin|nobare|plain]
Scored: status label or none (cut and unreadable left out). Refuse-on-conflict: a crop whose readings accept more than one
value accepts none. Correct = the printed label accepted; false accept = any other value on a labelled crop, any value on
a no-label crop. 95% one-sided Clopper-Pearson upper bound on false-accept crops."""
import json, sys
from scipy.stats import beta
r = json.load(open(sys.argv[1] + "/stack-reads.json")); L = json.load(open(sys.argv[2]))
n = lab = cor = bare = 0; fa = []
for o in L:
    if o["status"] not in ("label", "none") or o["crop"] not in r:
        continue
    a = r[o["crop"]]["accepted"]; a = a if len(set(a)) <= 1 else []
    n += 1; av = [round(v, 2) for v in a]
    if o["status"] == "label":
        lab += 1; l0 = round(float(o["label"]), 2); h = l0 in av; cor += h
        if any(abs(v - l0) > 1e-6 for v in av): fa.append(o["i"])
    elif av:
        fa.append(o["i"])
k = len(fa)
print(f"{sys.argv[1]}: correct {cor}/{lab} ({cor/lab:.1%}), false accepts {k}/{n} {fa}, bound {beta.ppf(.95, k+1, n-k):.2%}")
