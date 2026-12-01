"""Outcome classes on the 207 test crops for the v2 reader (cache from false_accept.py, READER=nnlex2).
PYTHONPATH=. work/ocr/.venv-train/bin/python breakdown_nn_v2.py <reads-v2.json> <tau> <g>"""
import collections, json, sys
from false_accept import FILES, ROOT
from tick_nn import text_for
from tick_score_v2 import accept_v2
lab = [o for f in FILES for o in json.load(open(ROOT / f)) if not o.get("note", "").startswith("label cut")]
r = json.load(open(sys.argv[1])); tau, g = float(sys.argv[2]), float(sys.argv[3])
c = collections.defaultdict(list); nl = collections.Counter()
for o in lab:
    e = r[o["crop"]]
    if o["label"] is None:
        nl["accepted against the label-value pool"] += 0
        nl["a chain's free read is a well-formed label"] += any(__import__("re").fullmatch(r"\d{2,3}g(\d0)?", ch["free"]) for ch in e["chains"])
        nl["no chain found"] += not e["chains"]
        continue
    if accept_v2(e, o["label"], tau, g):
        c["0 accepted correct"].append(o["i"]); continue
    if not e["chains"]:
        c["1 no chain found"].append(o["i"]); continue
    truth = (text_for(o["label"]), text_for(o["label"], True))
    frees = [ch["free"] for ch in e["chains"]]
    if any(f in truth for f in frees): c["2 free read right, below threshold"].append(o["i"])
    elif not any(frees): c["3 free read empty"].append(o["i"])
    else:
        t = truth[0]; best = max(e["chains"], key=lambda ch: ch["lpfree"])["free"]
        c["4 wrong read" + (" (whole/full form only)" if best[:best.find("g")] == t[:t.find("g")] else "")].append((o["i"], best, t))
print(sum(len(v) for v in c.values()), "labelled crops")
for k in sorted(c): print(f"  {len(c[k]):4d}  {k}  e.g. {c[k][:6]}")
print("no-label crops (22):", dict(nl))
