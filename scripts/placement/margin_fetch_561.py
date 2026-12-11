#!/usr/bin/env python3
"""Fetch the top margin (assembly diagram) of chosen 2nd-edition sheets, tile host (R2) only, for a look by eye.
Run from the vma-indochine root: VMA_TILES_R2=1 python3 <this> "Name" ... ; writes work/indochine-100k/margins-561/<id>.jpg
(third-party scans: local only, never committed)."""
import json, os, sys, socket
from pathlib import Path
import urllib3.util.connection as cn
cn.allowed_gai_family = lambda: socket.AF_INET
sys.path.insert(0, "work/ocr/scripts")
assert os.environ.get("VMA_TILES_R2") == "1"
import iiif_tiles as T
from vma_core import iiif as V
count = [0]; get = V._vma_get
def only_r2(u, *a, **k):
    assert u.startswith("https://tiles.maparchive.vn/"), u; count[0] += 1; return get(u, *a, **k)
V._vma_get = only_r2
W = Path("/Users/airm1/Work/Projects/vietnam-map-archive/work/indochine-100k"); OUT = W / "margins-561"; OUT.mkdir(exist_ok=True)
C = json.loads(Path(sys.argv[1]).read_text()); names = sys.argv[2:]
for nm in names:
    sid = C[nm]; d = json.loads((W / f"{sid}.json").read_text())["corners"]
    p = OUT / f"{sid}.jpg"
    if p.exists(): continue
    base = "https://iiif.maparchive.vn/iiif/" + sid; info = T.get_image_info(base)
    x0 = max(0, int(d["NW"][0]) - 500); x1 = min(info["width"], int(d["NE"][0]) + 500)
    y1 = int(min(d["NW"][1], d["NE"][1])) + 150
    im = T.fetch_crop_level0(base, x0, 0, x1 - x0, y1, 2400, max_workers=4)
    im.save(p, quality=85); print(nm, im.size, flush=True)
print("requests", count[0])
