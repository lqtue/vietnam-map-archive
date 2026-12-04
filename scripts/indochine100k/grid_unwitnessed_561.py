"""Which sheets has no independent witness confirmed in their cell? Witnesses: the height fit under grid placement
(terrain-grid-561.part*.json, passed the null test and within 250 m of the pooled shift) or the tick reader
(tick-v3-all: accepted expected values, 2 or more on each axis). Local files only. Run from the main checkout root.
Writes <worktree>/work/indochine-100k/grid-unwitnessed-561.json."""
import csv, glob, json
from pathlib import Path
W = Path(__file__).resolve().parents[2] / "work/indochine-100k"
ids = [r["sheet"] for r in csv.DictReader((W / "correction-561-d-table.csv").open())]
names = {r["sheet"]: r["name"] for r in csv.DictReader((W / "correction-561-d-table.csv").open())}
H = {r["sheet"]: r for f in glob.glob(str(W / "terrain-grid-561.part*.json")) for r in json.load(open(f))}
hills = {i for i, r in H.items() if r.get("accepted") and abs(r["east_m"] - 514) <= 250 and abs(r["north_m"] + 27) <= 250}
M = json.load(open("work/indochine-100k/tick-v3-all/accepts.json"))
vals = {}
for m in M.values():
    if m["accepted"]: vals.setdefault(m["map_id"], {}).setdefault(m["axis"], set()).add(round(m["target"], 1))
ticks = {i for i, a in vals.items() if len(a.get("latitude", ())) >= 2 and len(a.get("longitude", ())) >= 2}
left = [{"sheet": i, "name": names[i]} for i in ids if i not in hills and i not in ticks]
out = {"sheets": len(ids), "hill_witness": len(hills & set(ids)), "tick_witness": len(ticks & set(ids)),
       "either": len((hills | ticks) & set(ids)), "none": len(left), "none_rows": left}
(W / "grid-unwitnessed-561.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
print({k: v for k, v in out.items() if k != "none_rows"})
print("; ".join(x["name"] for x in left))
