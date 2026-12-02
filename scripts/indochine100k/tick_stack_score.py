"""Score stack-reads.json against a checked label file. python3 <this> <set dir> <labels json> [tau_box]
tau_box (default 4.0; 3.0 = the v3 bar): a value accepted only by a detector box or a join must beat this margin; values the
full crop accepts keep the v3 bar.
Scored: status label or none (cut and unreadable left out). Refuse-on-conflict: a crop whose readings accept more than one
value accepts none. Correct = the printed label accepted; false accept = any other value on a labelled crop, any value on
a no-label crop. 95% one-sided Clopper-Pearson upper bound on false-accept crops."""
import json, sys
from scipy.stats import beta
r = json.load(open(sys.argv[1] + "/stack-reads.json")); L = json.load(open(sys.argv[2]))
TB = float(sys.argv[3]) if len(sys.argv) > 3 else 4.0  # 4.0 set 2 Dec on the used sets (stops g3 #209), before gate C
n = lab = cor = bare = 0; fa = []; sheet = {}
for o in L:
    if o["status"] not in ("label", "none") or o["crop"] not in r:
        continue
    e = r[o["crop"]]; full = {round(v, 2) for v in e["full"]}; sb = e.get("score_box", {})
    a = e["accepted"] if len(set(e["accepted"])) <= 1 else []  # conflict is judged at the v3 bar, before the box bar
    a = [v for v in a if round(v, 2) in full or sb.get(str(v), -1e9) >= TB]
    n += 1; av = [round(v, 2) for v in a]; sh = o.get("sheet", o["crop"][:36]); sheet.setdefault(sh, False)
    if o["status"] == "label":
        lab += 1; l0 = round(float(o["label"]), 2); h = l0 in av; cor += h
        if any(abs(v - l0) > 1e-6 for v in av): fa.append(o["i"]); sheet[sh] = True
    elif av:
        fa.append(o["i"]); sheet[sh] = True
k = len(fa)
lo, hi = beta.ppf(.025, cor, lab - cor + 1), beta.ppf(.975, cor + 1, lab - cor)
ks, ns = sum(sheet.values()), len(sheet)
print(f"{sys.argv[1]} tau_box {TB}: correct {cor}/{lab} ({cor/lab:.1%}, 95% CI {lo:.1%}-{hi:.1%}), false accepts {k}/{n} {fa}, "
      f"bound {beta.ppf(.95, k+1, n-k):.2%}; each sheet once: {ks}/{ns}, bound {beta.ppf(.95, ks+1, ns-ks):.2%}; "
      f"PASS={beta.ppf(.95, k+1, n-k) <= .02 and cor/lab >= .85}")
