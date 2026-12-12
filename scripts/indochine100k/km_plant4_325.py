#!/usr/bin/env python3
"""Planted-fault check of reader v4 vs v3 on every typed 1st-edition sheet (rule in docs/research/km-reader-local-325.md)."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import km_reader3_325 as V3, km_reader4_325 as V4
W = Path(__file__).resolve().parents[2] / "work/indochine-100k"
SHIFTS = [(a, k) for a in (0, 1) for k in (-2, -1, 1, 2)] + [("d", (sx, sy)) for sx in (-1, 1) for sy in (-1, 1)]
STEP = (37.5, 50.0)

def sets():
    C = json.loads((W / "km-reader-325-ocr-server.json").read_text()); d, T = V3.crops()
    yield "development", [(c["id"], C[c["file"]], c["expect"]) for c in d]
    yield "v1 test", [(t["id"], C[t["file"]], t["expect"]) for t in T if t["kind"] == "sample" and t["file"] in C]
    for b, name in (("2", "v2 test"), ("3", "v3 test"), ("4", "GPU test (GPU texts)")):
        o = json.loads((W / f"km-read-blind{b}-325/ocr.json").read_text())
        k = json.loads((W / f"km-read-blind{b}-325/key.json").read_text())
        yield name, [(x["id"], o[x["file"]], x["expect"]) for x in k if x["kind"] == "sample" and x["file"] in o]

def shifted(e, s):
    e = list(e); a, k = s
    if a == "d": e[0] += k[0] * STEP[0]; e[1] += k[1] * STEP[1]
    else: e[a] += k * STEP[a]
    return e

out = {}
for name, rows in sets():
    S = {}
    for sid, tx, e in rows: S.setdefault(sid, []).append((tx, e))
    r = {"sheets": len(S)}
    for tag, V in (("v3", V3), ("v4", V4)):
        fixed = sum(V3.sheet([(V.decide(tx, e)[0], tx) for tx, e in cs]) == "fixed" for cs in S.values())
        plants = [(sid, s) for sid, cs in S.items() for s in SHIFTS
                  if V3.sheet([(V.decide(tx, shifted(e, s))[0], tx) for tx, e in cs]) == "fixed"]
        r[tag] = {"fixed": fixed, "plants_fixed": len(plants), "plants_tried": len(S) * len(SHIFTS), "which": plants[:10]}
    out[name] = r
    print(name, json.dumps(r, ensure_ascii=False, default=str))
tot = sum(v["v4"]["plants_fixed"] for v in out.values())
out["verdict"] = "pass" if tot == 0 else "FAIL"
print("v4 planted fixes:", tot, "->", out["verdict"])
(W / "km-plant4-325.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str))
