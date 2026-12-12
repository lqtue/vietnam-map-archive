#!/usr/bin/env python3
"""Development checks of reader v7 (rule in docs/research/km-reader-local-325.md)."""
import json, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import km_reader3_325 as V3, km_reader5_325 as V5, km_reader6_325 as V6, km_reader7_325 as V7
from km_plant4_325 import sets, SHIFTS, shifted, W
out = {}
for name, rows in sets():                       # (1) typed sets; their expect is unsigned in places, so sign is kept as stored
    S = {}
    for sid, tx, e in rows: S.setdefault(sid, []).append((tx, e))
    p = [(sid, s) for sid, cs in S.items() for s in SHIFTS if V7.sheet([(t, shifted(e, s)) for t, e in cs]) == "fixed"]
    out[name] = dict(sheets=len(S), v6=sum(V6.sheet(cs) == "fixed" for cs in S.values()),
                     v7=sum(V7.sheet(cs) == "fixed" for cs in S.values()), plants=len(p), which=p[:10])
    print(name, {k: v for k, v in out[name].items() if k != "which"})
c = json.loads((W / "cells-325.json").read_text()); g = json.loads((W / "km-cells-325/gpu/texts-gpu.json").read_text())
S = {n: [(g.get(f"c_{s['sheet']}.{k}.jpg", []), s["expect"][k]) for k in ("NW", "NE")] for n, s in c.items()}
p = [(n, s) for n, cs in S.items() for s in SHIFTS if V7.sheet([(t, shifted(e, s)) for t, e in cs]) == "fixed"]
tr = Counter((V6.sheet(cs), V7.sheet(cs)) for cs in S.values())
changed = {n: (V6.sheet(cs), V7.sheet(cs)) for n, cs in S.items() if V6.sheet(cs) != V7.sheet(cs)}
out["run v0.3"] = dict(sheets=len(S), plants=len(p), which=p[:20], transitions={f"{a}->{b}": v for (a, b), v in tr.items()}, changed=changed)
print("run v0.3 plants", len(p), dict(out["run v0.3"]["transitions"])); print("changed", changed)
tot = sum(v["plants"] for v in out.values())
print("v7 plants accepted:", tot)
(W / "km-plant7-325.json").write_text(json.dumps(out, indent=1, default=str, ensure_ascii=False))
