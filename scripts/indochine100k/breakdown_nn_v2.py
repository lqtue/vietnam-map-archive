"""Outcome classes on the test crops for the v2 / v2.1 reader (cache from false_accept.py, READER=nnlex2 or nnlex21).
PYTHONPATH=. work/ocr/.venv-train/bin/python breakdown_nn_v2.py <reads.json> <tau> <g>

Every labelled crop goes into exactly one class (checked: the classes add up to the number of labelled crops).
No-label crops are counted on their own. Classes, first match wins:
  A accepted correct          the gate accepts the printed value (some chain: LLR >= tau and guard >= g)
  B no chain found            the locator gave no candidate chain
  C right, below threshold    not accepted, but the most likely legal label on some chain is the printed value
  D wrong top label           not accepted, and on the most confident chain the most likely legal label differs:
      D1 whole-grade digits differ (a dropped or changed leading digit, e.g. 7g80 for 17g80), D2 minute digit differs,
      D3 whole-grade and minute digits right, form differs (114g vs 114g00), D4 other.
(An earlier version of this script printed the same totals, 188 / 2 / 1 / 16, but the ledger row and the report called 17 and
2 'not accepted' and then listed 19 more crops, which read as an overlap; the totals were 188 + 17 + 2 = 207.)"""
import collections, json, sys
from false_accept import FILES, ROOT
from tick_nn import lexicon, text_for
from tick_score_v2 import accept_v2
import torch
lab = [o for f in FILES for o in json.load(open(ROOT / f)) if not o.get("note", "").startswith("label cut")]
r = json.load(open(sys.argv[1])); tau, g = float(sys.argv[2]), float(sys.argv[3])
c = collections.defaultdict(list); nl = collections.Counter(); n_lab = n_nolab = 0
for o in lab:
    e = r[o["crop"]]; lex = lexicon(e["axis"])
    tops = []
    for ch in e["chains"]:
        lp = torch.tensor(ch["lp"]); k = int(lp.argmax()); tops.append((float(lp[k]), lex[k]))
    if o["label"] is None:
        n_nolab += 1
        nl["no chain found"] += not e["chains"]
        nl["a chain's free read is a well-formed label"] += any(__import__("re").fullmatch(r"\d{2,3}g(\d0)?", ch["free"]) for ch in e["chains"])
        continue
    n_lab += 1
    if accept_v2(e, o["label"], tau, g): c["A accepted correct"].append(o["i"])
    elif not e["chains"]: c["B no chain found"].append(o["i"])
    elif any(abs(t[1][0] - o["label"]) < 1e-6 for t in tops): c["C right, below threshold"].append(o["i"])
    else:
        top = max(tops)[1]; truth = text_for(o["label"]); tw = truth[:truth.index("g")]; vw = top[2][:top[2].index("g")]
        tm = truth[truth.index("g") + 1:]; vm = top[2][top[2].index("g") + 1:]
        if tw != vw: k = "D1 whole-grade digits differ"
        elif tm != vm and tm and vm: k = "D2 minute digit differs"
        elif abs(top[0] - o["label"]) < 1e-6: k = "D3 form differs"
        else: k = "D4 other"
        c[k].append((o["i"], top[2], truth))
assert sum(len(v) for v in c.values()) == n_lab
print(f"labelled crops {n_lab} (classes add up), no-label crops {n_nolab}")
for k in sorted(c): print(f"  {len(c[k]):4d}  {k}  e.g. {c[k][:5]}")
print("no-label crops:", dict(nl))
