#!/usr/bin/env python3
"""Number-to-cell witness (docs/research/number-cell-325.md). Writes work/indochine-100k/number-cell-325.json."""
import json, re
from collections import Counter
from pathlib import Path
from vma_place import route_325 as R
W = Path("work/indochine-100k"); MW = Path("/Users/airm1/Work/Projects/vietnam-map-archive/work/indochine-100k")
KNOWN = ["Kralanh (W)", "Kralanh (E)", "Pnom Koulen (E)", "Vang - Vieng (W)", "Vang - Vieng (E)", "Xieng - Khouang (W)",
         "Xieng - Thouang (E)", "Oudong (E)", "Battambang (E)", "Kompong -Cham (W)"]

def main():
    S = R.sheets(); cells = json.loads((W / "cells-325.json").read_text())
    scout = json.loads((W / "scout-cards-325.json").read_text())
    cat = {}
    for f in json.loads((MW / "grid-325/halves.geojson").read_text())["features"]:
        for m in f["properties"]["map_ids"]: cat[m] = (f["properties"]["sheet_number"], f["properties"]["part"])
    rows = {}
    for sid, s in S.items():
        if sid not in cat or s.get("record_nw") is None: continue
        num, part = cat[sid]; bis = "bis" in num; n = int(re.match(r"\d+", num).group())
        x, y = s["record_nw"]; wx = x if part == "W" else x - 37.5
        rows[sid] = dict(name=s["name"], n=n, bis=bis, part=part, west=round(wx, 1), north=round(y, 1),
                         anchor=cells.get(s["name"], {}).get("verdict") == "fixed", printed=scout.get(sid, {}).get("number"))
    def anchors_for(n, skip):
        A = {}
        for sid, r in rows.items():
            if r["anchor"] and not r["bis"] and r["n"] != skip: A.setdefault(r["n"], set()).add((r["west"], r["north"]))
        return A
    def predict(n, A, bis=False):
        if bis: return []
        P = []
        for (x, y) in A.get(n - 1, ()): P.append((round(x + 75, 1), y))
        for (x, y) in A.get(n + 1, ()): P.append((round(x - 75, 1), y))
        return P
    def verdict(P, west, north):
        if not P or len(set(P)) > 1: return "silent"
        return "confirm" if P[0] == (west, north) else "contradict"
    out = {}
    for sid, r in rows.items():
        A = anchors_for(r["n"], r["n"]); P = predict(r["n"], A, r["bis"])
        out[sid] = dict(r, predictions=P, verdict=verdict(P, r["west"], r["north"]))
    an = [v for v in out.values() if v["anchor"]]
    res = dict(sheets=len(out), anchors=len(an), anchor_verdicts=dict(Counter(v["verdict"] for v in an)),
               false_alarms=[v["name"] for v in an if v["verdict"] == "contradict"],
               all_verdicts=dict(Counter(v["verdict"] for v in out.values())),
               known={v["name"]: (v["verdict"], v["n"], v["predictions"], (v["west"], v["north"])) for v in out.values() if v["name"] in KNOWN})
    # planted errors on anchors: 8 one-cell moves (37.5 x 50) and 4 whole-sheet moves (75 x 50)
    moves = [(dx * 37.5, dy * 50) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if (dx, dy) != (0, 0)] + [(75, 0), (-75, 0), (0, 100), (0, -100)]
    pc = Counter()
    for v in an:
        A = anchors_for(v["n"], v["n"]); P = predict(v["n"], A, v["bis"])
        for dx, dy in moves: pc[verdict(P, round(v["west"] + dx, 1), round(v["north"] + dy, 1))] += 1
    res["plants"] = dict(pc)
    # odd sheets with a printed number: predicted whole-sheet cell
    allA = anchors_for(-1, -1); odd = {}
    for sid, c in scout.items():
        if c.get("number") and sid not in cat:
            P = predict(c["number"], allA); odd[S[sid]["name"]] = dict(number=c["number"], predictions=sorted(set(P)))
    res["odd_hints"] = odd
    (W / "number-cell-325.json").write_text(json.dumps(dict(result=res, sheets=out), indent=1, ensure_ascii=False))
    print(json.dumps(res, indent=1, ensure_ascii=False))

if __name__ == "__main__":
    main()
