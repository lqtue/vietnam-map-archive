#!/usr/bin/env python3
"""Flagger run 4 = run 3 + S12 (printed ticks vs catalogue). Rule: PLAN-100k.md. Writes flag4m2-561.json."""
import json, sys, contextlib, io
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
with contextlib.redirect_stdout(io.StringIO()):
    import flag3_561 as F3
names, label, over50, up = F3.names, F3.label, F3.over50, F3.up
A = json.loads(Path("/Users/airm1/Work/Projects/vietnam-map-archive/work/indochine-100k/tick-v3-all/accepts.json").read_text())
ax = defaultdict(lambda: defaultdict(lambda: [0, 0]))
for v in A.values():
    c = ax[v["map_id"]][v["axis"]]; c[1] += 1; c[0] += bool(v["accepted"])
def s12(sid):
    d = ax.get(sid, {})
    for a, b in (("longitude", "latitude"), ("latitude", "longitude")):
        if d.get(a, [0, 0])[1] >= 2 and d[a][0] == 0 and d.get(b, [0, 0])[0] >= 1: return True
    return False
sig = {sid: F3.sig[sid] + (["S12 ticks vs catalogue"] if s12(sid) else []) for sid in F3.sig}
allnames = set(names.values()); harm, other = F3.harm, F3.allnames - F3.harm
flagged = {names[s] for s in sig if sig[s]}
missed = sorted(harm - flagged); ff = sorted(other & flagged)
bad50 = sorted(n for n in allnames - flagged if n in over50)
by = lambda n: sig[[s for s in names if names[s] == n][0]]
out = {"flagged": len(flagged),
       "bar1_harm": {"caught": len(harm & flagged), "of": len(harm), "missed": {n: over50.get(n, "misfiled") for n in missed}, "verdict": "pass" if not missed else "FAIL"},
       "bar2_false_flags": {"n": len(ff), "of": len(other), "share": round(len(ff) / len(other), 3), "upper95": round(up(len(ff), len(other)), 3),
                            "verdict": "pass" if len(ff) <= .10 * len(other) else "FAIL", "new_S12_false": [n for n in ff if "S12 ticks vs catalogue" in by(n)]},
       "bar3_correctness": {"unflagged_over_50m": {n: over50[n] for n in bad50}, "verdict": "pass" if not bad50 else "FAIL"},
       "S12_fires": sum("S12 ticks vs catalogue" in v for v in sig.values()),
       "S12_on_harm": [n for n in sorted(harm) if "S12 ticks vs catalogue" in by(n)]}
Path("work/indochine-100k/flag4m2-561.json").write_text(json.dumps({**out, "per_sheet": {names[s]: sig[s] for s in sig}}, indent=1, ensure_ascii=False))
print(json.dumps(out, indent=1, ensure_ascii=False))
