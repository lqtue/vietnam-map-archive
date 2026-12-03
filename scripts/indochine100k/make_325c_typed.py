"""Gate C, blind typed pass: a fresh, empty label file in a new order (addendum in tick-blind-gate-325c.md).

python3 <this>   -> work/indochine-100k/tick-labels-325c-typed.json (refuses to overwrite)

Copies only the draw's fields (sheet, name, side, axis, target, box, crop) from tick-labels-325c-blind300.json. Nothing
from the y/n pass (status, shown, yes, label, text, secs) is copied, so the page cannot show an old answer. The order is
shuffled with seed 20261204+1 = 20261205; `orig` keeps the draw index. label_page.py serves this file with the key 325c."""
import json, random
from pathlib import Path

W = Path(__file__).resolve().parents[2] / "work/indochine-100k"
OUT = W / "tick-labels-325c-typed.json"
if OUT.exists():
    raise SystemExit(f"{OUT.name} exists")
draw = json.loads((W / "tick-labels-325c-blind300.json").read_text())
rows = [{"orig": o["i"], **{k: o[k] for k in ("sheet", "name", "side", "axis", "target", "box", "crop")}} for o in draw]
random.Random(20261205).shuffle(rows)
for i, r in enumerate(rows):
    r["i"] = i
OUT.write_text(json.dumps(rows, indent=1))
print(len(rows), "rows ->", OUT)
