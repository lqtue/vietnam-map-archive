"""Draw OSM roads and rivers over crops of the old sheet at the live placement (red) and the option-C placement (green).
Local viewing only: the crops are third-party scans, the output is not committed.
Run from the main checkout root:  python3 <this> <outdir> <item-key>...   (item key = r1:<i> or r2:<i>)"""
import json, math, sys, importlib.util
from pathlib import Path
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve(); T = HERE.parents[2] / "work/indochine-100k"
spec = importlib.util.spec_from_file_location("osm", HERE.parent / "osm_check_561.py"); osm = importlib.util.module_from_spec(spec); spec.loader.exec_module(osm)
S = osm.S; D = Path("work/indochine-100k")
nodes, ways = {}, []
for f in (D / "osm-check-561/overpass").glob("*.json"):
    for e in json.loads(f.read_text()).get("elements", []):
        if e["type"] == "node": nodes[e["id"]] = (e["lon"], e["lat"])
        elif e["type"] == "way" and ("highway" in e.get("tags", {}) or "waterway" in e.get("tags", {})): ways.append(e)
out = Path(sys.argv[1])
for key in sys.argv[2:]:
    rnd, i = key.split(":"); sfx = "" if rnd == "r1" else "-r2"
    it = [o for o in json.loads((T / f"osm-check-561{sfx}-items.json").read_text()) if o["i"] == int(i)][0]
    sid = it["sheet"]; raw = json.loads((D / f"{sid}.json").read_text()); cor = json.loads((D / f"correction-561-c/{sid}.json").read_text())
    im = Image.open(D / f"osm-check-561/crops{sfx}/{i}.png").convert("RGB"); dr = ImageDraw.Draw(im)
    for w in ways:
        pts = [nodes[n] for n in w["nodes"] if n in nodes]
        for col, d in (((220, 30, 30), raw), ((20, 160, 40), cor)):
            xy = [(x - it["x0"], y - it["y0"]) for x, y in (osm.ll_to_px(d, *p) for p in pts)]
            if any(-50 < x < S + 50 and -50 < y < S + 50 for x, y in xy): dr.line(xy, fill=col, width=2)
    for col, d in (((220, 30, 30), raw), ((20, 160, 40), cor)):
        x, y = osm.ll_to_px(d, it["lon"], it["lat"]); x -= it["x0"]; y -= it["y0"]
        dr.ellipse([x - 9, y - 9, x + 9, y + 9], outline=col, width=3)
    im.save(out / f"{rnd}_{i}_{raw['name'].replace(' ', '_')}.png"); print(key, raw["name"], round(it["lat"], 2))
