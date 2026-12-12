#!/usr/bin/env python3
"""Rescore reader v7 with the amended check (signed typed values; plants skipped on the 7 K-contradicted sheets)."""
import json, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "work/placement"))
import km_reader6_325 as V6, km_reader7_325 as V7
from km_plant4_325 import sets, SHIFTS, shifted, W
from vma_place import route_325 as M
SKIP = {"Phu - Diên (W)", "Phu - Diên (E)", "Vang - Vieng (W)", "Vang - Vieng (E)", "Xieng - Khouang (W)", "Xieng - Thouang (E)", "Kralanh (E)"}
REC = {sid: s for sid, s in M.sheets().items()}
def signed(sid, e):
    s = REC.get(sid)
    if not s or s["record_nw"] is None: return None
    x0, y = s["record_nw"]; xs = [x0, x0 + s["record_wkm"]]
    x = [v for v in xs if abs(abs(v) - abs(e[0])) < 1e-6]
    return [x[0], y] if len(x) == 1 and abs(abs(y) - abs(e[1])) < 1e-6 else None
out = {}; bad = 0
for name, rows in sets():
    S = {}; nos = 0
    for sid, tx, e in rows:
        se = signed(sid, e)
        if se is None: nos += 1; continue
        S.setdefault(sid, []).append((tx, se))
    p = [(sid, s) for sid, cs in S.items() for s in SHIFTS if V7.sheet([(t, shifted(e, s)) for t, e in cs]) == "fixed"]
    out[name] = dict(sheets=len(S), unsigned_dropped=nos, v6=sum(V6.sheet(cs) == "fixed" for cs in S.values()),
                     v7=sum(V7.sheet(cs) == "fixed" for cs in S.values()), plants=len(p), which=p)
    bad += len(p); print(name, {k: v for k, v in out[name].items() if k != "which"}, p[:5])
c = json.loads((W / "cells-325.json").read_text()); g = json.loads((W / "km-cells-325/gpu/texts-gpu.json").read_text())
S = {n: [(g.get(f"c_{s['sheet']}.{k}.jpg", []), s["expect"][k]) for k in ("NW", "NE")] for n, s in c.items()}
p = [(n, s) for n, cs in S.items() if n not in SKIP for s in SHIFTS if V7.sheet([(t, shifted(e, s)) for t, e in cs]) == "fixed"]
out["run v0.3"] = dict(sheets=len(S), skipped=sorted(SKIP), plants=len(p), which=p,
                       fixed_v6=sum(V6.sheet(cs) == "fixed" for cs in S.values()), fixed_v7=sum(V7.sheet(cs) == "fixed" for cs in S.values()))
bad += len(p); print("run v0.3", {k: v for k, v in out["run v0.3"].items() if k not in ("which", "skipped")}, p)
out["verdict"] = "pass" if bad == 0 else "FAIL"; print("counted plants:", bad, out["verdict"])
(W / "km-plant8-325.json").write_text(json.dumps(out, indent=1, default=str, ensure_ascii=False))
