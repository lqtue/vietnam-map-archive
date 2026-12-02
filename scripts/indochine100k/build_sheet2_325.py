"""Exploratory (2026-12-02): build tick-325-sheet2 = the crops of tick-325-sheet (held folders, as built for the first count)
plus tick-325-rest, minus every gate-C name. Symlinks only.
python3 <this> <work/indochine-100k dir>   (main checkout)"""
import json, sys
from pathlib import Path
W = Path(sys.argv[1]).resolve(); WT = Path(__file__).resolve().parents[2] / "work/indochine-100k"
gatec = {o["crop"] for o in json.loads((WT / "tick-labels-325c-blind300.json").read_text())}
old = json.loads((W / "tick-325-sheet/draw.json").read_text())
rest = json.loads((W / "tick-325-rest/draw-rest.json").read_text())
out = [dict(o) for o in old if o["crop"] not in gatec]
have = {o["crop"] for o in out}
for o in rest:
    if o["crop"] in gatec or o["crop"] in have or not (W / "tick-325-rest/crops" / o["crop"]).exists():
        continue
    out.append({k: o[k] for k in ("crop", "sheet", "name", "side", "axis", "target")} | {"src": "tick-325-rest"})
D = W / "tick-325-sheet2"; (D / "crops").mkdir(parents=True, exist_ok=True)
for i, o in enumerate(out):
    o["i"] = i; l = D / "crops" / o["crop"]
    if not l.exists():
        l.symlink_to((W / o["src"] / "crops" / o["crop"]).resolve())
    assert l.exists() and o["crop"] not in gatec
(D / "draw.json").write_text(json.dumps(out, indent=1))
assert not ({p.name for p in (D / "crops").iterdir()} & gatec)
print(len(old), "old;", len(out), "in set;", len({o["sheet"] for o in out}), "sheets;", sum(o["src"] == "tick-325-rest" for o in out), "new; gate C names in set: 0 (asserted)")
