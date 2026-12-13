"""Plant check of reader v12 (sibling + swap plants) on the run's sheets (rule: docs/research/km-reader-local-325.md, 'Reader v11').
-> work/indochine-100k/km-plant12-325.json. Run once."""
import json, sys
from collections import Counter
from pathlib import Path
HERE = Path(__file__).parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[1] / "work/placement"))
import km_plant10_325 as P10
import km_reader12_325 as V
W = P10.W
T4 = json.loads((P10.KC / "bottom/targets4.json").read_text()); TXT = P10.texts_all()
S = {}
for sid, t in T4.items():
    S[t["name"]] = {c: (TXT[f"{sid}.{c}"], t["expect"][c]) for c in ("NW", "NE", "SW", "SE") if f"{sid}.{c}" in TXT}
by = {}
for n in S: by.setdefault(V.base(n), {})[V.half(n)] = n
def sib_of(n):
    h = V.half(n); o = {"W": "E", "E": "W"}.get(h); s = by.get(V.base(n), {}).get(o) if o else None
    if not s: return None
    a = next(iter(S[n].values()))[1]; b = next(iter(S[s].values()))[1]
    return s if abs(abs(b[0] - a[0]) - 37.5) < 1e-6 or True else None
def shift(cs, s): return {c: (t, P10.shifted(e, s)) for c, (t, e) in cs.items()}
verd = {n: V.sheet(cs, S[sib_of(n)] if sib_of(n) else None) for n, cs in S.items()}
v10 = {n: V.V10.sheet(list(cs.values())) for n, cs in S.items()}
plants = []
for n, cs in S.items():
    if n in P10.SKIP: continue
    sb = sib_of(n); sib = S[sb] if sb else None
    for s in P10.SHIFTS:
        if V.sheet(shift(cs, s), sib) == "fixed": plants.append((n, s))
    if sb:                                      # W/E swap: this half claims its sibling's cell, corner by corner of the whole sheet
        sx = next(iter(sib.values()))[1][0] - next(iter(cs.values()))[1][0]
        if V.sheet(shift(cs, (0, sx / 37.5)), sib) == "fixed": plants.append((n, "swap"))
new = sorted(n for n in S if verd[n] == "fixed" and v10[n] != "fixed")
out = dict(sheets=len(S), plants=len(plants), which=plants, v10=dict(Counter(v10.values())), v12=dict(Counter(verd.values())),
           newly_fixed=new, verdict="pass" if not plants else "FAIL")
(W / "km-plant12-325.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str)); print(json.dumps(out, indent=1, ensure_ascii=False, default=str))
