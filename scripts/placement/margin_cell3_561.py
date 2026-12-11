#!/usr/bin/env python3
"""Misfiling check, development run 3 (PLAN-100k.md): sheet key = number + b + half, from the diagram.
Own key: number and half from the structure fit (diagram-fit-561.json), half confirmed by the letter vote, b from the
title line or the own column's b vote. Neighbour keys: fit labels per box, b from the column vote, whole sheets
(one-line boxes) dropped. A sheet's cell is predicted from every neighbour whose key belongs to a trusted sheet
(its cell minus the box offset: 37.5 km per column, 50 km per row); verdict when >= 2 neighbours agree and none disagree.
Writes work/indochine-100k/margin-cell3-561.json."""
import ast, json, re, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))
from diagram_boxes import boxes
from diagram_glyphs import glyphs
import diagram_letters_561 as L
W = Path("work/indochine-100k")
FIT = L.FIT; IDS = L.IDS
rows = {r["name"]: r for r in json.loads((W / "grid-cells-561.json").read_text())["rows"]}
src = open("scripts/indochine100k/grid_trial_561.py").read(); k = src.index("{", src.index("MOVED ="))
MP = ast.literal_eval(src[k:src.index("}", k) + 1])
moved = {n: tuple(MP[r["sheet"][:8]]) for n, r in rows.items() if r["sheet"][:8] in MP}
s = open("scripts/placement/margin_read_561.py").read(); h = {"re": re}
exec(s[s.index("PAT = re.compile"):s.index("for name, sid in ids.items():")], h)
MR = json.loads((W / "margin-reads-561.json").read_text())
M = np.load("/private/tmp/claude-501/s/783858484331/scratchpad/letters-model.npz")

def letter(f):
    z = (f - M["mu"]) / M["sd"]; dw, de = np.linalg.norm(z - M["W"]), np.linalg.norm(z - M["E"])
    return ("W" if dw < de else "E") if abs(dw - de) >= 4 else None

keys, nb = {}, {}
for n, f in FIT.items():
    if not f or n not in rows or n not in IDS: continue
    p = W.parent.parent / ""; a = np.asarray(Image.open(L.D / f"{IDS[n]}.jpg").convert("RGB"))
    B = boxes(a); colb = defaultdict(list); lab = {}; agree = dis = 0
    for bx in B:
        x0, y0, x1, y1 = bx["bbox"]; g = glyphs(a[y0 + 2:y1 - 2, x0 + 2:x1 - 2]); c = (round(bx["dc"]), round(bx["dr"]))
        colb[c[0]].append(g["b"])
        fl = f["labels"].get(f"{c[0]},{c[1]}")
        if not fl: continue
        if g["lines"] == 1: continue                                    # whole sheet box: no half, skip
        lf = L.lower_glyph(a, bx); lt = letter(lf) if lf is not None else None
        if lt: agree += lt == fl[1]; dis += lt != fl[1]
        lab[c] = fl
    if dis > agree: continue                                            # letters contradict the fitted half: abstain
    bcol = {c: sum(v) >= 2 for c, v in colb.items()}
    t = h["parse"](MR.get(n, {}).get("lines", [])) or {}
    if t.get("number") and t["number"] != f["n"]: continue             # title and diagram disagree: abstain
    ownb = bool(t.get("b")) or bcol.get(0, False)
    keys[n] = (f["n"], ownb, f["h"])
    nb[n] = {c: (num, (bcol.get(c[0], False) if c[0] != 0 else ownb), half) for c, (num, half) in lab.items() if c != (0, 0)}

trusted = defaultdict(list)
for n, kk in keys.items():
    if n not in moved: trusted[kk].append(n)
out, found, fa, judged = {}, {}, [], 0
for n, kk in keys.items():
    votes = []
    for (dc, dr), key in nb[n].items():
        ms = [m for m in trusted.get(key, []) if m != n]
        if len(ms) != 1: continue
        r = rows[ms[0]]; votes.append((r["x_left"] - 37.5 * dc, r["y_bottom"] + 50 * dr))
    cnt = Counter(votes)
    if not cnt: continue
    best, nbest = cnt.most_common(1)[0]
    if nbest < 2 or len(cnt) > 1: out[n] = {"verdict": None, "votes": dict(Counter(map(str, votes)))}; continue
    judged += 1; cat = (rows[n]["x_left"], rows[n]["y_bottom"]); mism = best != cat
    out[n] = {"key": kk, "pred": best, "catalogue": cat, "mismatch": mism, "n": nbest}
    if n in moved: found[n] = {"flagged": mism, "right_cell": best == moved[n]}
    elif mism: fa.append(n)
summ = {"keys": len(keys), "judged": judged, "moved_with_key": [m for m in moved if m in keys], "moved": found,
        "false_alarms": fa, "trusted_judged": judged - len(found)}
(W / "margin-cell3-561.json").write_text(json.dumps({"summary": summ, "sheets": out}, indent=1, ensure_ascii=False, default=str))
print(json.dumps(summ, indent=1, ensure_ascii=False))
