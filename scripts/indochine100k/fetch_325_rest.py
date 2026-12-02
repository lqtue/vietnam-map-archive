"""Exploratory (2026-12-02, not a gate): fetch every series-325 label crop we do not hold yet, from tiles.maparchive.vn only.

work/ocr/.venv/bin/python <this> <325-graticule dir>   (from the main checkout's work/indochine-100k)
  -> tick-325-rest/crops/<crop>, tick-325-rest/draw-rest.json
Pool as in blind_sample_325c.py (probe sheets, fault sheets, gate A and gate B spent), minus gate C's 300 (by name), minus every
crop name held in tick-325-lon-v2, tick-325b, tick-325-train, tick-325-blind. Gate C's crops are never fetched or read."""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(Path.cwd() / "work/ocr/scripts"))
from indochine325_labels import label_boxes_v2, clip
import iiif_tiles as T

GRAT = Path(sys.argv[1]); MAIN = GRAT.parent
WT = HERE.parents[1] / "work/indochine-100k"
probe = {r["sheet"] for r in json.loads((GRAT / "label-compare.json").read_text())["rows"]}
spent = {(o["sheet"], o["name"], o["side"]) for f in ("tick-labels-325-blind300.json", "tick-labels-325b-blind300.json")
         for o in json.loads((WT / f).read_text())}
fault = set(json.loads((WT / "tick-325-split.json").read_text())["excluded"])
gatec = {o["crop"] for o in json.loads((WT / "tick-labels-325c-blind300.json").read_text())}
held = {p.name for d in ("tick-325-lon-v2", "tick-325b", "tick-325-train", "tick-325-blind") for p in (MAIN / d / "crops").glob("*.png")}
pool = []
for p in sorted(GRAT.glob("*-*-*-*-*.json")):
    res = json.loads(p.read_text())
    if "border_candidates" not in res or res.get("expected_lon") is None or res["id"] in probe or res["id"] in fault:
        continue
    W, H = res["size"]
    for name, sides in label_boxes_v2(res).items():
        for side, box in sides:
            if (res["id"], name, side) in spent:
                continue
            x0, y0, x1, y1 = clip(box, W, H)
            if x1 - x0 >= 60 and y1 - y0 >= 40:
                pool.append({"sheet": res["id"], "name": name, "side": side, "axis": "longitude" if name.startswith("lon") else "latitude",
                             "target": name[3:], "box": [x0, y0, x1, y1], "crop": f"{res['id']}_{name}_{side}.png"})
rest = [o for o in pool if o["crop"] not in gatec and o["crop"] not in held]
assert not ({o["crop"] for o in rest} & gatec)
print(f"pool {len(pool)}; gate C in pool {sum(o['crop'] in gatec for o in pool)}; held in pool {sum(o['crop'] in held for o in pool)}; to fetch {len(rest)} on {len({o['sheet'] for o in rest})} sheets")
OUT = MAIN / "tick-325-rest"; crops = OUT / "crops"; crops.mkdir(parents=True, exist_ok=True)
bad = []
for k, o in enumerate(rest):
    o["i"] = k; p = crops / o["crop"]
    if p.exists():
        continue
    x0, y0, x1, y1 = o["box"]; st = {}
    try:
        im = T.fetch_crop_level0("https://iiif.maparchive.vn/iiif/" + o["sheet"], x0, y0, x1 - x0, y1 - y0, x1 - x0, stats=st, max_workers=6)
    except Exception as e:
        bad.append((o["crop"], str(e)[:80])); continue
    if st.get("coverage", 0) < 1.0:
        bad.append((o["crop"], f"coverage {st.get('coverage')}")); continue
    im.save(p)
(OUT / "draw-rest.json").write_text(json.dumps(rest, indent=1))
print(len(rest), "to fetch;", len(list(crops.glob("*.png"))), "saved;", len(bad), "failed", bad[:10])
