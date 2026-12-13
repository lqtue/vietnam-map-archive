"""1/16 scans of the 2nd-edition sheets for the twin check (rule: docs/research/twin-check-325.md).
Cached 1/3 scans are downsampled; the rest are fetched from the tile host (IPv4 only).
Run from vma-indochine: VMA_TILES_R2=1 python3 scripts/indochine100k/twin_fetch_561.py"""
import json, os, socket, sys
from pathlib import Path
import urllib3.util.connection as c
c.allowed_gai_family = lambda: socket.AF_INET
_gai = socket.getaddrinfo
def _v4(*a, **k):
    k["family"] = socket.AF_INET
    if len(a) > 2: a = a[:2] + a[3:]
    return _gai(*a, **k)
socket.getaddrinfo = _v4
REPO = Path(__file__).resolve().parents[2]
MAIN = Path.home() / "Work/Projects/vietnam-map-archive"
sys.path.insert(0, str(REPO / "work/ocr/scripts"))
import iiif_tiles as T
from vma_core import iiif as V
from PIL import Image
count = [0]; _get = V._vma_get
def only_r2(u, *a, **k):
    assert u.startswith("https://tiles.maparchive.vn/"), u; count[0] += 1; return _get(u, *a, **k)
V._vma_get = only_r2
if not os.environ.get("VMA_TILES_R2"): sys.exit("set VMA_TILES_R2=1")
F = 16
OUT = REPO / "work/indochine-100k/twin-561"; C3 = MAIN / "work/indochine-100k/terrain-561"
trial = json.loads((REPO / "work/indochine-100k/grid-trial-561-refined.json").read_text())["sheets"]
n = 0
for s in trial:
    sid = s["sheet"]; p = OUT / f"{sid}.png"
    if p.exists(): continue
    b = "https://iiif.maparchive.vn/iiif/" + sid
    info = T.get_image_info(b)
    if (C3 / f"{sid}.png").exists():
        im = Image.open(C3 / f"{sid}.png").convert("RGB"); im = im.resize((info["width"] // F, round(im.height * (info["width"] // F) / im.width)), Image.LANCZOS)
    else:
        st = {}
        try: im = T.fetch_crop_level0(b, 0, 0, info["width"], info["height"], info["width"] // F, stats=st, max_workers=6)
        except RuntimeError as e: print("skip", sid, str(e)[:90], flush=True); continue
        if st.get("coverage", 0) < 1: print("coverage", sid, st, flush=True); continue
    im.convert("RGB").save(p); n += 1
    json.dump({"w": info["width"], "h": info["height"], "f": info["width"] / im.width}, open(OUT / f"{sid}.json", "w"))
    if n % 25 == 0: print("saved", n, "requests so far", count[0], flush=True)
print("done", n, "requests", count[0])
