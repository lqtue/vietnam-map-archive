"""Refetch the series-325 gate's longitude crops with label_boxes_v2 (boxes reach 240 px both ways from the frame line).
Placement check only: the gate crops are spent, so any reader score on these crops is exploratory.

work/ocr/.venv/bin/python <this> work/indochine-100k/325-graticule work/indochine-100k/tick-325-lon-v2   (main checkout)
  -> <out>/crops/<crop>, <out>/boxes.json. tiles.maparchive.vn only (fetch_crop_level0); coverage < 1 is not saved."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path.cwd() / "work/ocr/scripts"))
from indochine325_labels import label_boxes_v2, clip
import iiif_tiles as T

GRAT, OUT = Path(sys.argv[1]), Path(sys.argv[2])
lab = json.loads((Path(__file__).resolve().parents[2] / "work/indochine-100k/tick-labels-325-blind300.json").read_text())
crops = OUT / "crops"; crops.mkdir(parents=True, exist_ok=True)
rows, bad = [], []
for o in lab:
    if o["axis"] != "longitude":
        continue
    res = json.loads((GRAT / f"{o['sheet']}.json").read_text())
    W, H = res["size"]
    box = dict(label_boxes_v2(res)[o["name"]])[o["side"]]
    x0, y0, x1, y1 = clip(box, W, H)
    rows.append({"i": o["i"], "crop": o["crop"], "old_box": o["box"], "box": [x0, y0, x1, y1], "old_status": o.get("status"), "old_label": o.get("label")})
    p = crops / o["crop"]
    if p.exists():
        continue
    st = {}
    try:
        im = T.fetch_crop_level0("https://iiif.maparchive.vn/iiif/" + o["sheet"], x0, y0, x1 - x0, y1 - y0, x1 - x0, stats=st, max_workers=6)
    except Exception as e:
        bad.append((o["i"], str(e)[:80])); continue
    if st.get("coverage", 0) < 1.0:
        bad.append((o["i"], f"coverage {st.get('coverage')}")); continue
    im.save(p)
(OUT / "boxes.json").write_text(json.dumps(rows, indent=1))
print(len(rows), "longitude crops;", len(list(crops.glob("*.png"))), "saved;", len(bad), "failed", bad[:5])
