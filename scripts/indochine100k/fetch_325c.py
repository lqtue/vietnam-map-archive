"""Fetch the gate-C crops (tick-labels-325c-blind300.json) from tiles.maparchive.vn only (fetch_crop_level0).

work/ocr/.venv/bin/python <this> work/indochine-100k/tick-325c   (from the main checkout root)
  -> <out>/crops/<crop>; a crop with tile coverage < 1 is not saved and is listed as failed."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd() / "work/ocr/scripts"))
import iiif_tiles as T

OUT = Path(sys.argv[1]); crops = OUT / "crops"; crops.mkdir(parents=True, exist_ok=True)
draw = json.loads((Path(__file__).resolve().parents[2] / "work/indochine-100k/tick-labels-325c-blind300.json").read_text())
bad = []
for o in draw:
    p = crops / o["crop"]
    if p.exists():
        continue
    x0, y0, x1, y1 = o["box"]; st = {}
    try:
        im = T.fetch_crop_level0("https://iiif.maparchive.vn/iiif/" + o["sheet"], x0, y0, x1 - x0, y1 - y0, x1 - x0, stats=st, max_workers=6)
    except Exception as e:
        bad.append((o["i"], str(e)[:80])); continue
    if st.get("coverage", 0) < 1.0:
        bad.append((o["i"], f"coverage {st.get('coverage')}")); continue
    im.save(p)
print(len(draw), "drawn;", len(list(crops.glob("*.png"))), "saved;", len(bad), "failed", bad[:5])
