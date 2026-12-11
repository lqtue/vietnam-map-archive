#!/usr/bin/env python3
"""Score the margin witness (PLAN-100k.md 'Margin witness'): printed sheet number -> cell, leave-one-out, against the
catalogue cell. Reads margin-reads-561.json (run margin_read_561.py first). Writes margin-cell-561.json."""
import json, re, ast
from pathlib import Path
from scipy.stats import beta
W = Path("work/indochine-100k")
up = lambda k, n: float(beta.ppf(.95, k + 1, n - k)) if k < n else 1.0
s = open("scripts/placement/margin_read_561.py").read()
g = {"re": re}; exec(s[s.index("PAT = re.compile"):s.index("for name, sid in ids.items():")], g)
reads = json.loads((W / "margin-reads-561.json").read_text())
rows = {r["name"]: r for r in json.loads((W / "grid-cells-561.json").read_text())["rows"]}
src = open("scripts/indochine100k/grid_trial_561.py").read(); k = src.index("MOVED ="); k = src.index("{", k)
moved_px = ast.literal_eval(src[k:src.index("}", k) + 1])
moved = {n: moved_px[r["sheet"][:8]] for n, r in rows.items() if r["sheet"][:8] in moved_px}

P = {}
for n, v in reads.items():
    p = g["parse"](v.get("lines", [])) if "lines" in v else None
    if p and n in rows: P[n] = p
def wx(n):  # x_left of the W half (or whole sheet) implied by this sheet's catalogue cell
    return rows[n]["x_left"] - (37.5 if P[n]["half"] == "E" else 0)

def predict(n, pool):
    p = P[n]; key = (p["number"], p["b"])
    same = [m for m in pool if (P[m]["number"], P[m]["b"]) == key]
    if same:
        m = same[0]; x = wx(m) + (37.5 if p["half"] == "E" else 0); return (x, rows[m]["y_bottom"]), f"same number ({m})"
    for d in (1, -1, 2, -2):
        nb = [m for m in pool if P[m]["number"] == p["number"] + d and not P[m]["b"] and not p["b"]]
        if nb:
            m = nb[0]; x = wx(m) - 75 * d + (37.5 if p["half"] == "E" else 0)
            return (x, rows[m]["y_bottom"]), f"row neighbour {p['number'] + d} ({m}), assumed 75 km step"
    return None, "no neighbour number"

trusted = [n for n in P if n not in moved]
out, alarms, verdicts = {}, [], {}
for n in P:
    pool = [m for m in trusted if m != n]
    c, how = predict(n, pool)
    cat = (rows[n]["x_left"], rows[n]["y_bottom"])
    v = "no verdict" if c is None else ("agrees" if c == cat else "disagrees")
    out[n] = {"printed": P[n], "catalogue": cat, "predicted": c, "how": how, "verdict": v,
              "moved_to": moved.get(n), "predicted_equals_printed_corners": (c == tuple(moved[n])) if n in moved and c else None}
read_ok = [n for n in out if out[n]["verdict"] != "no verdict"]
fa = [n for n in read_ok if n not in moved and out[n]["verdict"] == "disagrees"]
summary = {"sheets": len(rows), "number_parsed": len(P), "with_verdict": len(read_ok),
           "bar1_moved": {n: [out[n]["verdict"], out[n]["predicted_equals_printed_corners"]] for n in moved if n in out},
           "bar1_missing_read": [n for n in moved if n not in out],
           "bar2_false_alarms": {"count": len(fa), "of": len([n for n in read_ok if n not in moved]),
                                 "upper95": round(up(len(fa), len([n for n in read_ok if n not in moved])), 3),
                                 "sheets": {n: [out[n]["printed"]["number"], out[n]["printed"]["half"], out[n]["how"], out[n]["catalogue"], out[n]["predicted"]] for n in fa}},
           "no_verdict": [n for n in out if out[n]["verdict"] == "no verdict"],
           "not_parsed": [n for n in rows if n not in P]}
(W / "margin-cell-561.json").write_text(json.dumps({"summary": summary, "sheets": out}, indent=1, ensure_ascii=False))
print(json.dumps(summary, indent=1, ensure_ascii=False))
