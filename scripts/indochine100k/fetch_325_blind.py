"""Fetch the series-325 blind crops (tiles.maparchive.vn only, via fetch_crop_level0). Writes <out>/crops/<crop>.
work/ocr/.venv/bin/python fetch_325_blind.py <out dir>   (from the main checkout). A crop with tile coverage < 1 is not saved."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd() / "work/ocr/scripts"))
import iiif_tiles as T
lab = json.loads((Path(__file__).resolve().parents[2] / "work/indochine-100k/tick-labels-325-blind300.json").read_text())
out = Path(sys.argv[1]) / "crops"; out.mkdir(parents=True, exist_ok=True)
bad = []
for o in lab:
    p = out / o["crop"]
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
print(len(list(out.glob("*.png"))), "crops saved;", len(bad), "failed", bad[:5])
