#!/usr/bin/env python3
"""Fetch the assembly-diagram corner of each top margin at full resolution (tile host / R2 only).
Box = right of the 'CARTE DE L'INDOCHINE' line found in margin-reads-561.json, mapped back to scan pixels.
Run from the vma-indochine root: VMA_TILES_R2=1 python3 <this> <name->id json>. Writes .../diagrams-561/<id>.jpg (local only)."""
import json, os, re, sys, socket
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
M = Path("/Users/airm1/Work/Projects/vietnam-map-archive/work/indochine-100k"); OUT = M / "diagrams-561"; OUT.mkdir(exist_ok=True)
reads = json.loads(Path("work/indochine-100k/margin-reads-561.json").read_text())
ids = json.loads(Path(sys.argv[1]).read_text())
for n, sid in ids.items():
    p = OUT / f"{sid}.jpg"; v = reads.get(n)
    if p.exists() or not v or "boxes" not in v: continue
    d = json.loads((M / f"{sid}.json").read_text())["corners"]
    base = "https://iiif.maparchive.vn/iiif/" + sid; info = T.get_image_info(base)
    mx0 = max(0, int(d["NW"][0]) - 500); mx1 = min(info["width"], int(d["NE"][0]) + 500); k = (mx1 - mx0) / v["width"]
    cbs = [b for t, b in zip(v["lines"], v["boxes"]) if re.search(r"IND[O0]", t, re.I)]
    if cbs: a0, a1, b1 = cbs[0][2] - 60, v["width"], cbs[0][3] + 40
    else: a0, a1, b1 = int(v["width"] * .85), v["width"], 260
    X0, X1, Y1 = int(mx0 + a0 * k), min(info["width"], int(mx0 + a1 * k)), int(b1 * k)
    im = T.fetch_crop_level0(base, X0, 0, X1 - X0, Y1, X1 - X0, max_workers=4)
    im.save(p, quality=90); print(n, im.size, flush=True)
print("requests", count[0])
