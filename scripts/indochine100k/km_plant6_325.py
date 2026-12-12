#!/usr/bin/env python3
"""Planted-fault check of reader v6 vs v5 on every typed 1st-edition sheet (development)."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import km_reader3_325 as V3, km_reader5_325 as V5, km_reader6_325 as V6
from km_plant4_325 import sets, SHIFTS, shifted, W
def v5(cs): return V3.sheet([(V5.decide(t, e)[0], t) for t, e in cs])
out = {}
for name, rows in sets():
    S = {}
    for sid, tx, e in rows: S.setdefault(sid, []).append((tx, e))
    r = {"sheets": len(S)}
    for tag, f in (("v5", v5), ("v6", V6.sheet)):
        r[tag] = {"fixed": sum(f(cs) == "fixed" for cs in S.values()),
                  "plants_fixed": [(sid, s) for sid, cs in S.items() for s in SHIFTS if f([(t, shifted(e, s)) for t, e in cs]) == "fixed"]}
    out[name] = r
    print(name, r["sheets"], {t: (r[t]["fixed"], len(r[t]["plants_fixed"])) for t in ("v5", "v6")})
print("v6 plants accepted:", sum(len(v["v6"]["plants_fixed"]) for v in out.values()))
(W / "km-plant6-325.json").write_text(json.dumps(out, indent=1, default=str))
