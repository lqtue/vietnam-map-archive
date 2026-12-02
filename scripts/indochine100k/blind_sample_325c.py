"""Draw the blind sample for series-325 gate C (the stack-join candidate): 300 new label crops. No fetch, no reader output.
Copied from blind_sample_325b.py; changes: gate B's 300 crops are spent too, a new seed, and a shown value per crop
(the expected tick, or about 1 in 6 a planted wrong value, ±0.2 or ±1 grade) for the y/n label page. Which ones are
planted goes to a separate key file that the label page never reads.

python3 blind_sample_325b.py <325-graticule dir>   (from the main checkout's work/indochine-100k)
  -> <worktree>/work/indochine-100k/tick-labels-325c-blind300.json and tick-labels-325c-plant-key.json   (seed 20261204)
Pool: every label crop that indochine325_labels.label_boxes_v2 gives (wide longitude boxes) on the graticule sheets, minus
  - every crop of the 12 probe sheets (label-compare.json), as in gate A;
  - every (sheet, line, side) already drawn in gate A (tick-labels-325-blind300.json) or gate B (tick-labels-325b-blind300.json), spent;
  - both halves of the catalogue-fault sheets 35, 84, 85, 88, 159 (tick-325-split.json "excluded").
Kept: crops fetched for the tick-nn5 training half (tick-325-train/crops). Only Tesseract read them, to label training
data for tick-nn5, which is not the reader under test; no person labelled them and no rule was set on them. Counted.
Seeded; at most 2 per sheet: one from every sheet in shuffled order, then a second from the same order until 300."""
import json, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from indochine325_labels import label_boxes_v2, clip

SEED, N, PER, PLANT = 20261204, 300, 2, 1 / 6
GRAT = Path(sys.argv[1])
WT = Path(__file__).resolve().parents[2] / "work/indochine-100k"
MAIN = GRAT.parent
probe = {r["sheet"] for r in json.loads((GRAT / "label-compare.json").read_text())["rows"]}
spent = {(o["sheet"], o["name"], o["side"]) for f in ("tick-labels-325-blind300.json", "tick-labels-325b-blind300.json")
         for o in json.loads((WT / f).read_text())}
train = set()
for p in (MAIN / "tick-325-train/crops").glob("*.png"):
    sheet, name, side = p.stem.rsplit("_", 2)
    train.add((sheet, name, side))
fault = set(json.loads((WT / "tick-325-split.json").read_text())["excluded"])
by, n_spent, n_train = {}, 0, 0
for p in sorted(GRAT.glob("*-*-*-*-*.json")):
    res = json.loads(p.read_text())
    if "border_candidates" not in res or res.get("expected_lon") is None or res["id"] in probe or res["id"] in fault:
        continue
    W, H = res["size"]
    for name, sides in label_boxes_v2(res).items():
        for side, box in sides:
            k = (res["id"], name, side)
            if k in spent:
                n_spent += 1; continue
            n_train += k in train
            x0, y0, x1, y1 = clip(box, W, H)
            if x1 - x0 >= 60 and y1 - y0 >= 40:
                by.setdefault(res["id"], []).append({"sheet": res["id"], "name": name, "side": side,
                                                     "axis": "longitude" if name.startswith("lon") else "latitude",
                                                     "target": name[3:], "box": [x0, y0, x1, y1]})
rng = random.Random(SEED)
order = sorted(by); rng.shuffle(order)
for v in by.values(): rng.shuffle(v)
pick = []
for rnd in range(PER):
    for s in order:
        if len(pick) < N and len(by[s]) > rnd:
            pick.append(by[s][rnd])
key = {}
for i, o in enumerate(pick):
    o["i"] = i; o["crop"] = f"{o['sheet']}_{o['name']}_{o['side']}.png"
    t = float(o["target"]); o["shown"] = t
    if rng.random() < PLANT:  # a planted wrong value: does a y answer check the print, or trust the page?
        o["shown"] = round(t + rng.choice([-1.0, -0.2, 0.2, 1.0]), 2); key[i] = o["shown"]
(WT / "tick-labels-325c-blind300.json").write_text(json.dumps(pick, indent=1))
(WT / "tick-labels-325c-plant-key.json").write_text(json.dumps(key, indent=1))
print(len(by), "sheets in the pool,", sum(map(len, by.values())), "crops (left out:", n_spent, "spent,", n_train, "(kept) training-half,",
      len(fault), "fault sheets,", len(probe), "probe sheets);", len(pick), "drawn on", len({o["sheet"] for o in pick}), "sheets;",
      sum(o["axis"] == "longitude" for o in pick), "longitude;", len(key), "planted")
