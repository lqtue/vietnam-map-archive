"""Score the typed corner values (rule: docs/research/type-cells-325.md, with the amendment of 13 Dec made after the
result, Tuệ's "ok"). -> work/indochine-100k/km-type-325/score.json"""
import json
from collections import Counter
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]; O = REPO / "work/indochine-100k/km-type-325"
P = json.loads((REPO / "work/placement/vma_place/profiles/indochine-100k-1st.json").read_text())
FO = set(P["grid"]["false_origin_sheets"]); X0, Y0 = P["grid"]["false_origin_km"]
# amendment (after the result): Claude's look at the crop replaces a typing slip, crop c-file -> values
LOOK = {("Viêt - Trì (W)", "SW"): [75.0, 450.0]}       # crop reads "75 K" and "450 K." (typed 540)
key = {k["i"]: k for k in json.loads((O / "key.json").read_text())}; ans = {a["i"]: a for a in json.loads((O / "answers.json").read_text())}

def ab(v): return [abs(x) for x in v]
def value(k, a):
    v = LOOK.get((k["name"], k["corner"])) or (a.get("vals") if a.get("status") == "typed" else None)
    if not v or len(v) != 2: return None
    if k["name"] in FO:          # false origin, labels turned: horizontal (typed first) = up + Y0, vertical = X0 + across
        h, w = v; return [abs(w - X0), abs(h - Y0)]
    return ab(v)
bad = 0; S = {}
for i, k in key.items():
    v = value(k, ans.get(i, {}))
    if k["kind"] == "filler": bad += v is not None and v != ab(k["expect"])
    else: S.setdefault(k["name"], []).append((k["corner"], ab(k["expect"]), v))
res = {}
for n, cs in sorted(S.items()):
    t = [c for c in cs if c[2] is not None]
    res[n] = "not read" if not t else ("fixed by typing" if all(c[2] == c[1] for c in t) else "contradicts")
out = dict(fillers_bad=bad, sheets=res, amended="13 Dec after the result: false-origin conversion; Claude's look for Viêt-Trì (W) SW")
(O / "score.json").write_text(json.dumps(out, indent=1, ensure_ascii=False)); print(Counter(res.values()), "fillers bad", bad)
print({n: v for n, v in res.items() if v != "fixed by typing"})
