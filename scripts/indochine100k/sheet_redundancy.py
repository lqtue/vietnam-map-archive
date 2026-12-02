"""Sheet-level redundancy in the frozen v3 series run (tick-v3-all/accepts.json): how many sheets have accepted ticks
under several sheet rules. Run from the main checkout: python3 <this>. No reader call, no fetch."""
import json
from collections import defaultdict
d = json.load(open("work/indochine-100k/tick-v3-all/accepts.json"))
sh = defaultdict(lambda: defaultdict(set))
for k, v in d.items():
    if v["accepted"]:
        sh[v["map_id"]][(v["axis"], k.split("_")[1])].add(v["target"])
maps = {v["map_id"] for v in d.values()}
def n(s, ax): return len(set().union(*([t for (a, _), t in s.items() if a == ax] or [set()])))
def both(s, ax):
    A, B = ("T", "B") if ax == "longitude" else ("L", "R")
    return len(s.get((ax, A), set()) & s.get((ax, B), set()))
rules = {">=2 ticks per axis": lambda s: n(s, "longitude") >= 2 and n(s, "latitude") >= 2,
         ">=1 tick per axis": lambda s: n(s, "longitude") >= 1 and n(s, "latitude") >= 1,
         ">=1 per axis, >=3 in all": lambda s: min(n(s, "longitude"), n(s, "latitude")) >= 1 and n(s, "longitude") + n(s, "latitude") >= 3,
         "one value on both opposite edges, each axis": lambda s: both(s, "longitude") >= 1 and both(s, "latitude") >= 1}
print("sheets", len(maps), "accepted crops", sum(v["accepted"] for v in d.values()))
for name, f in rules.items():
    print(f"{name}: {sum(1 for m in maps if f(sh[m]))}")
