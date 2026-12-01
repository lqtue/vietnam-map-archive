"""Series 325: split sheets 50/50 (seed 20261202) and fetch label crops (label_boxes_v2) on the TRAIN half only.

work/ocr/.venv/bin/python harvest_325_train.py work/indochine-100k/325-graticule work/indochine-100k/tick-325-train   (main checkout)
  -> work/indochine-100k/tick-325-split.json (in the worktree): {"train": [...], "test": [...], "excluded": [...]}
  -> <out>/crops/<sheet>_<name>_<side>.png and <out>/attempts.csv (map_id,name,side,axis,target,crop) for train_tick_nn_v2.
The test half is never fetched here: its unused crops are kept for the next blind gate. Sheets with a known catalogue
fault (both halves of sheets 35, 84, 85, 88, 159; tick-blind-gate-325.md) are in neither half.
tiles.maparchive.vn only (fetch_crop_level0); a crop with coverage < 1 is skipped. Resumable."""
import csv, json, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path.cwd() / "work/ocr/scripts"))
from indochine325_labels import label_boxes_v2, clip

SEED = 20261202
EXCLUDE = {"f834ac44-b644-48e6-90fe-d20032e45e60", "3f82b037-dfbf-41d4-bb81-2b87874238bc",
           "3258f393-e69d-4621-af29-1191ce88851c", "f38da67e-97fa-4049-9f0d-cac08ad81203",
           "adcbef30-0861-4e37-a945-8c90d428b7e0", "17a0da3d-fd2f-4cb9-8ad1-e374d0081e17",
           "fe09ee69-a37a-48ae-a5f0-aac6df3212c3", "7f2e5c30-65b7-44bf-8a4e-f52dc64ffa22",
           "3c3da051-3c82-451d-9d8f-3eb4d581affc", "03cb6e47-b2a3-4716-a972-907bc9980f11"}
GRAT, OUT = Path(sys.argv[1]), Path(sys.argv[2])
SPLIT = Path(__file__).resolve().parents[2] / "work/indochine-100k/tick-325-split.json"

res = {}
for p in sorted(GRAT.glob("*-*-*-*-*.json")):
    r = json.loads(p.read_text())
    if "border_candidates" in r and r.get("expected_lon") is not None:
        res[r["id"]] = r
ids = sorted(i for i in res if i not in EXCLUDE)
random.Random(SEED).shuffle(ids)
half = len(ids) // 2
split = {"seed": SEED, "train": sorted(ids[:half]), "test": sorted(ids[half:]), "excluded": sorted(EXCLUDE & set(res))}
if SPLIT.exists() and json.loads(SPLIT.read_text()) != split:
    sys.exit("split file differs from this run; refusing to overwrite")
SPLIT.write_text(json.dumps(split, indent=1))
print("train", len(split["train"]), "test", len(split["test"]), "excluded", len(split["excluded"]))

if len(sys.argv) > 3 and sys.argv[3] == "--plan":  # count crops and pixels only, no fetch
    n = px = 0
    for sid in split["train"]:
        r = res[sid]; W, H = r["size"]
        for name, sides in label_boxes_v2(r).items():
            for side, box in sides:
                x0, y0, x1, y1 = clip(box, W, H)
                if x1 - x0 >= 60 and y1 - y0 >= 40:
                    n += 1; px += (x1 - x0) * (y1 - y0)
    print(f"plan: {n} crops, {px / 1e6:.1f} M px")
    sys.exit()

import iiif_tiles as T
crops = OUT / "crops"; crops.mkdir(parents=True, exist_ok=True)
rows, bad = [], []
for sid in split["train"]:
    r = res[sid]; W, H = r["size"]
    for name, sides in label_boxes_v2(r).items():
        for side, box in sides:
            x0, y0, x1, y1 = clip(box, W, H)
            if x1 - x0 < 60 or y1 - y0 < 40:
                continue
            c = f"{sid}_{name}_{side}.png"
            p = crops / c
            if not p.exists():
                st = {}
                try:
                    im = T.fetch_crop_level0("https://iiif.maparchive.vn/iiif/" + sid, x0, y0, x1 - x0, y1 - y0, x1 - x0, stats=st, max_workers=6)
                except Exception as e:
                    bad.append((c, str(e)[:60])); continue
                if st.get("coverage", 0) < 1.0:
                    bad.append((c, "coverage")); continue
                im.save(p)
            rows.append({"map_id": sid, "name": r.get("name", ""), "side": side,
                         "axis": "longitude" if name.startswith("lon") else "latitude", "target": name[3:], "crop": c})
with (OUT / "attempts.csv").open("w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["map_id", "name", "side", "axis", "target", "crop"]); w.writeheader(); w.writerows(rows)
print(len(rows), "crops on", len({r["map_id"] for r in rows}), "train sheets;", len(bad), "failed", bad[:5])
