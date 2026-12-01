"""Draw the blind sample for the series-325 gate: 300 (sheet, line, side) label crops. No fetch, no reader output.

work/ocr/.venv/bin/python blind_sample_325.py <325-graticule dir>   (from the main checkout)
  -> work/indochine-100k/tick-labels-325-blind300.json   (seed 20261208)
Pool: every label crop box that indochine325_labels.label_boxes gives for the sheets with a probe result, minus the 84 crops
already in label-compare.json and every crop of those 12 sheets. Seeded; at most 2 per sheet: one from every sheet in
shuffled order, then a second from the same order until 300. Crops are fetched afterwards (tiles.maparchive.vn only)."""
import json, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from indochine325_labels import label_boxes, clip

SEED, N, PER = 20261208, 300, 2
GRAT = Path(sys.argv[1])
OUT = Path(__file__).resolve().parents[2] / "work/indochine-100k/tick-labels-325-blind300.json"
seen = {r["sheet"] for r in json.loads((GRAT / "label-compare.json").read_text())["rows"]}
by = {}
for p in sorted(GRAT.glob("*-*-*-*-*.json")):
    res = json.loads(p.read_text())
    if "border_candidates" not in res or res.get("expected_lon") is None or res["id"] in seen:
        continue
    W, H = res["size"]
    for name, sides in label_boxes(res).items():
        for side, box in sides:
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
for i, o in enumerate(pick): o["i"] = i; o["crop"] = f"{o['sheet']}_{o['name']}_{o['side']}.png"
OUT.write_text(json.dumps(pick, indent=1))
print(len(by), "sheets in the pool,", sum(map(len, by.values())), "crops;", len(pick), "drawn on", len({o["sheet"] for o in pick}), "sheets")
