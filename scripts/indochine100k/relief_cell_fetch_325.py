"""Fetch every 1st-edition scan at 1/8 size from the tile host (rule: docs/research/relief-cell-325.md).
Run: VMA_TILES_R2=1 python3 scripts/indochine100k/relief_cell_fetch_325.py [limit]"""
import json, os, socket, sys
from pathlib import Path
import urllib3.util.connection as c
c.allowed_gai_family = lambda: socket.AF_INET
_gai = socket.getaddrinfo                     # IPv6 to the tile host hangs ~10 s per connection (13 Dec): IPv4 only
def _v4(*a, **k):
    k["family"] = socket.AF_INET
    if len(a) > 2: a = a[:2] + a[3:]
    return _gai(*a, **k)
socket.getaddrinfo = _v4
REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "work/ocr/scripts"))
import iiif_tiles as T
from vma_core import iiif as V
count = [0]; _get = V._vma_get
def only_r2(u, *a, **k):
    assert u.startswith("https://tiles.maparchive.vn/"), u; count[0] += 1; return _get(u, *a, **k)
V._vma_get = only_r2
if not os.environ.get("VMA_TILES_R2"): sys.exit("set VMA_TILES_R2=1")
F = 16
out = REPO / "work/indochine-100k/relief-325"
L = json.loads((REPO / "work/indochine-100k/first-325/live-after-write-2026-12-07.json").read_text())
ids = sorted(L["ann"]); lim = int(sys.argv[1]) if len(sys.argv) > 1 else None
n = 0
for sid in ids[:lim]:
    p = out / f"{sid}.png"
    if p.exists(): continue
    b = "https://iiif.maparchive.vn/iiif/" + sid
    info = T.get_image_info(b); st = {}
    try: im = T.fetch_crop_level0(b, 0, 0, info["width"], info["height"], info["width"] // F, stats=st, max_workers=6)
    except RuntimeError as e: print("skip", sid, str(e)[:90], flush=True); continue
    if st.get("coverage", 0) < 1: print("coverage", sid, st, flush=True); continue
    im.convert("RGB").save(p); n += 1
    json.dump({"w": info["width"], "h": info["height"], "f": info["width"] / im.width}, open(out / f"{sid}.json", "w"))
    print("saved", sid, im.size, "requests so far", count[0], flush=True)
print("done", n, "requests", count[0])
