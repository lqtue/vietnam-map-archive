#!/usr/bin/env python3
"""Structure-fit diagram reader (PLAN-100k.md, diagram reader amendment) and its scoring on the 40 test sheets.
python3 <this> score   -> scores the 40 once against diagram-test-40-key.json, writes diagram-fit-test-40.json
python3 <this> all     -> fits every sheet, writes diagram-fit-561.json"""
import json, re, sys
from pathlib import Path
from scipy.stats import beta
W = Path("work/indochine-100k"); PL = Path("work/placement")
reads = json.loads((W / "diagram-box-reads-561.json").read_text())
up = lambda k, n: float(beta.ppf(.95, k + 1, n - k)) if k < n else 1.0
import re as _re
_s = open("scripts/placement/margin_read_561.py").read(); _h = {"re": _re}
exec(_s[_s.index("PAT = re.compile"):_s.index("for name, sid in ids.items():")], _h)
MR = json.loads((W / "margin-reads-561.json").read_text())
def title(name):
    v = MR.get(name, {}); p = _h["parse"](v.get("lines", [])) if v else None
    half = next((("W" if x.strip().lower() == "ouest" else "E") for x in v.get("lines", []) if x.strip().lower() in ("ouest", "est")), None)
    return (p and p["number"]), half
NEED = 5
FIX = str.maketrans({"I": "1", "l": "1", "|": "1", "!": "1", "O": "0", "o": "0", "D": "0"})

def parse(t):
    m = re.search(r"\d{1,3}", t.translate(FIX))
    return m.group(0) if m else None

def cells(B):
    out = {}
    for b in B:
        rc, rr = round(b["dc"]), round(b["dr"])
        if abs(b["dc"] - rc) < .3 and abs(b["dr"] - rr) < .3 and -1 <= rc <= 1 and -1 <= rr <= 1 \
           and .8 <= b["w_units"] <= 1.25 and .8 <= b["h_units"] <= 1.25:
            out[(rc, rr)] = parse(b.get("text", ""))
    return out

VAR = "std"   # 'std'; 'Wb' = own sheet is the W half of a b pair (left neighbour carries the same number);
              # 'Eb' = a b pair follows the own E sheet (right neighbour carries the same number)
def expected(n, h, a, b, dc, dr, v=None):
    v = v or VAR
    m = n + {-1: -a, 0: 0, 1: b}[dr]
    if h == "W": return {-1: (m if v == "Wb" else m - 1, "E"), 0: (m, "W"), 1: (m, "E")}[dc]
    return {-1: (m, "W"), 0: (m, "E"), 1: (m if v == "Eb" else m + 1, "W")}[dc]

def fit(B, name=None):
    t, th = title(name) if name else (None, None)
    C = cells(B)
    if not C: return None
    ns = {int(v) + d for v in C.values() if v for d in (-14, -13, -12, -11, -10, -9, -8, -7, -6, -5, -1, 0, 1, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14) if 1 <= int(v) + d <= 240} | ({t} if t else set())
    res = []
    for n in ns:
        for h, var in (("W", "std"), ("E", "std"), ("W", "Wb"), ("E", "Eb")):
            for a in range(5, 15):
                for bb in range(5, 15):
                    sc = co = 0; supa = supb = False
                    for (dc, dr), v in C.items():
                        if not v: continue
                        e = str(expected(n, h, a, bb, dc, dr, var)[0])
                        if v == e:
                            sc += 1; supa |= dr == -1; supb |= dr == 1
                        elif v in e: pass
                        else: co += 1
                    sc += (t == n) + (th == h) if t or th else 0           # the title line votes once for n and once for h
                    res.append((sc, -co, n, h, a, bb, supa, supb, var))
    if not res: return None
    res.sort(reverse=True)
    sc, nco, n, h, a, bb, supa, supb, var = res[0]
    if sc < NEED or -nco > 1: return None
    ties = [r for r in res if r[:2] == res[0][:2]]
    if any((r[2], r[3]) != (n, h) for r in ties): return None
    rows = {0}
    if supa and all(r[4] == a for r in ties): rows.add(-1)
    if supb and all(r[5] == bb for r in ties): rows.add(1)
    lab = {}
    for bx in B:
        rc, rr = round(bx["dc"]), round(bx["dr"])
        if (rc, rr) in cells([bx]) or ((rc, rr) in C and rr in rows):
            vars_ = {r[8] for r in ties}
            if (rc, rr) in C and rr in rows and (rc == 0 or len(vars_) == 1) and ((rc, rr) == (0, 0) or re.search(r"[0-9Il|O$S]", bx.get("text", ""))): lab[(rc, rr)] = expected(n, h, a, bb, rc, rr, var)
    return {"n": n, "h": h, "a": a, "b": bb, "variant": var, "score": sc, "contra": -nco, "labels": lab}

if sys.argv[1] == "score":
    K = json.loads((PL / "diagram-test-40-key.json").read_text())["key"]
    wrong, acc, tot, centre = [], 0, 0, {}
    for name, grid in K.items():
        f = fit(reads.get(name, []), name)
        keyc = {(c - 1, r - 1): grid[r][c] for r in range(3) for c in range(3)}
        tot += sum(1 for v in keyc.values() if v)
        own = next(v.rstrip("*") for v in keyc.values() if v.endswith("*"))
        centre[name] = "abstained" if not f else ("right" if f"{f['n']}{f['h']}" == own else f"WRONG ({f['n']}{f['h']} vs {own})")
        for cell, (num, half) in (f["labels"].items() if f else []):
            acc += 1
            if f"{num}{half}" != keyc[cell].rstrip("*"): wrong.append([name, list(cell), f"{num}{half}", keyc[cell]])
    out = {"accepted_boxes": acc, "wrong": len(wrong), "wrong_upper95": round(up(len(wrong), acc), 3) if acc else None,
           "key_boxes_nonempty": tot, "coverage": round(acc / tot, 3),
           "bar1_wrong_le_2pct_bound": acc > 0 and up(len(wrong), acc) <= .02, "bar2_coverage_ge_80pct": acc / tot >= .8,
           "bar3_centre_right_or_abstained": all(not v.startswith("WRONG") for v in centre.values()),
           "centre": centre, "wrong_boxes": wrong}
    (W / "diagram-fit-test-40.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps({k: v for k, v in out.items() if k != "centre"}, indent=1, ensure_ascii=False))
    from collections import Counter; print(Counter(v.split(" ")[0] for v in centre.values()))
else:
    allf = {}
    for name, B in reads.items():
        f = fit(B, name); allf[name] = f and {**f, "labels": {f"{k[0]},{k[1]}": v for k, v in f["labels"].items()}}
    (W / "diagram-fit-561.json").write_text(json.dumps(allf, indent=1, ensure_ascii=False))
    print(sum(1 for v in allf.values() if v), "of", len(allf), "fitted")
