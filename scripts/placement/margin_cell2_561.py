#!/usr/bin/env python3
"""Margin witness run 2 (PLAN-100k.md): double-read number, half from 'Ouest'/'Est', cell from diagram neighbour votes.
Reads margin-reads-561.json; writes margin-cell2-561.json."""
import json, re, ast
from collections import Counter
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
moved = {n: tuple(moved_px[r["sheet"][:8]]) for n, r in rows.items() if r["sheet"][:8] in moved_px}
FIX = str.maketrans({"I": "1", "l": "1", "O": "0", "o": "0", "%": "", "$": ""})

def diagram(v, cb):
    """3x3 boxes -> {(dc, dr): (number or None, half or None)}; dc -1..1 left->right, dr -1..1 top->bottom."""
    T = [(t.strip(), b) for t, b in zip(v["lines"], v["boxes"]) if b[0] >= cb[2] - 40 and b[1] < cb[3] + 35 and t.strip()]
    if not T: return {}
    x0 = min(b[0] for _, b in T); x1 = max(b[2] for _, b in T); y0 = min(b[1] for _, b in T); y1 = max(b[3] for _, b in T)
    cw, rh = (x1 - x0) / 3, (y1 - y0) / 3
    if cw < 8 or rh < 8: return {}
    nums, lets = {}, {}
    for t, b in T:
        r = min(2, max(0, int(((b[1] + b[3]) / 2 - y0) / rh)))
        tt = t.translate(FIX)
        if re.fullmatch(r"[WEwF]", t):
            c = min(2, max(0, int(((b[0] + b[2]) / 2 - x0) / cw))); lets[(c, r)] = "W" if t in "Ww" else "E"; continue
        digits = re.sub(r"[^0-9b ]", "", tt)
        parts = digits.split()
        if len(parts) == 1:
            p = parts[0]; span = max(1, round((b[2] - b[0]) / cw))
            if span > 1 and len(p) % span == 0: parts = [p[i:i + len(p) // span] for i in range(0, len(p), len(p) // span)]
        if not parts: continue
        c0 = int((b[0] - x0) / cw + 0.25); step = (b[2] - b[0]) / cw / len(parts)
        for i, p in enumerate(parts):
            c = min(2, max(0, int(((b[0] + (i + .5) * step * cw) - x0) / cw)))
            m = re.fullmatch(r"(\d{1,3})(b?)", p)
            if m: nums[(c, r)] = (int(m.group(1)), bool(m.group(2)))
    return {(c - 1, r - 1): (nums.get((c, r)), lets.get((c, r))) for c in range(3) for r in range(3)}

P, out = {}, {}
for n, v in reads.items():
    if n not in rows or "boxes" not in v: continue
    t = g["parse"](v["lines"])
    cbs = [b for x, b in zip(v["lines"], v["boxes"]) if re.search(r"IND[O0]", x, re.I)]
    D = diagram(v, cbs[0]) if cbs else {}
    centre = D.get((0, 0), (None, None))[0]
    half = next((("W" if x.strip().lower() == "ouest" else "E") for x in v["lines"] if x.strip().lower() in ("ouest", "est")), None)
    num = t["number"] if t and centre and t["number"] == centre[0] else None
    P[n] = {"title_read": t and t["number"], "diagram_centre": centre and centre[0], "number": num,
            "bis": bool(t and t["b"]), "half": half, "diagram": {f"{a},{b}": x for (a, b), x in D.items()}}

def cell(n): return (rows[n]["x_left"], rows[n]["y_bottom"])
trusted = {m for m in P if m not in moved and P[m]["number"] is not None}
for n, p in P.items():
    if p["number"] is None: out[n] = {**p, "verdict": "no verdict", "why": "number reads disagree or missing"}; continue
    votes = []
    for key, (nb, h) in p["diagram"].items():
        dc, dr = map(int, key.split(","))
        if (dc, dr) == (0, 0) or not nb: continue
        cands = [m for m in trusted if m != n and P[m]["number"] == nb[0] and P[m]["bis"] == nb[1] and (h is None or P[m]["half"] in (h, None))]
        if len(cands) == 1:
            x, y = cell(cands[0]); votes.append((x - 37.5 * dc, y + 50 * dr))
    cnt = Counter(votes); best = cnt.most_common(1)
    if best and best[0][1] >= 2 and best[0][1] >= 2 / 3 * len(votes):
        pred = best[0][0]; v = "agrees" if pred == cell(n) else "disagrees"
    else: pred, v = None, "no verdict"
    out[n] = {**p, "votes": len(votes), "predicted": pred, "catalogue": cell(n), "verdict": v,
              "right_cell_if_moved": (pred == moved[n]) if n in moved and pred else None}
judged = [n for n in out if out[n]["verdict"] != "no verdict"]
fa = [n for n in judged if n not in moved and out[n]["verdict"] == "disagrees"]
summ = {"sheets": len(out), "number_double_read": sum(p["number"] is not None for p in P.values()), "with_verdict": len(judged),
        "bar1_moved": {n: [out[n]["verdict"], out[n].get("right_cell_if_moved"), out[n]["title_read"], out[n]["diagram_centre"]] for n in moved},
        "bar2_false_alarms": {"count": len(fa), "of": len([n for n in judged if n not in moved]),
                              "upper95": round(up(len(fa), len([n for n in judged if n not in moved])), 3),
                              "sheets": {n: [out[n]["number"], out[n]["half"], out[n]["catalogue"], out[n]["predicted"], out[n]["votes"]] for n in fa}}}
(W / "margin-cell2-561.json").write_text(json.dumps({"summary": summ, "sheets": out}, indent=1, ensure_ascii=False, default=list))
print(json.dumps(summ, indent=1, ensure_ascii=False))
