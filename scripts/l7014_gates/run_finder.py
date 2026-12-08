#!/usr/bin/env python3
"""Step (a): run corners() (default GATE, expect=None) on each final sheet's raster only. Writes work/l7014-gates/finder.json
BEFORE any scoring. Nothing but the PDF path is passed.  python3 -I scripts/l7014_gates/run_finder.py"""
import json, sys, time
from pathlib import Path
sys.path.insert(0, "scripts/l7014")
import l7014_neatline as N
W = Path("work/l7014-gates")
out = {}
for s in json.loads((W / "final.json").read_text())["final"]:
    t0 = time.time()
    r = N.corners(W / "pdf" / f"{s}.pdf")
    if r is None:
        out[s] = {"result": None}
    else:
        c, lines, Wd, Ht, (good, why) = r
        out[s] = {"result": "ok", "corners": c, "lines": lines, "W": Wd, "H": Ht, "quad_ok": good, "why": why}
    print(s, out[s]["result"], out[s].get("quad_ok"), [out[s]["corners"][k]["ok"] for k in ("NW","NE","SE","SW")] if r else "", round(time.time()-t0,1), flush=True)
(W / "finder.json").write_text(json.dumps(out, indent=1))
