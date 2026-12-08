#!/usr/bin/env python3
"""Lineage vs error, 2nd edition 1:100k (rule: docs/research/lineage-100k.md).
  fetch  : top-left margin note of every sheet with an accepted height fit -> montages (no shifts shown)
  score  : notes.json (read by Claude) + height-fit shifts -> score.json"""
import json, sys, random
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve(); ROOT = HERE.parents[2]
W = ROOT / "work/lineage-100k"
T = Path.home() / "Work/Projects/vma-indochine/work/indochine-100k"
SHARED = np.array([514.0, -27.0])


def rows():
    out = []
    for p in ("terrain-grid-561.part0.json", "terrain-grid-561.part1.json"):
        out += [r for r in json.loads((T / p).read_text()) if r.get("accepted")]
    out.sort(key=lambda r: r["name"])
    return out


def fetch():
    sys.path.insert(0, str(Path.home() / "Work/Projects/vietnam-map-archive/work/core"))
    from vma_core.iiif import fetch_crop, _cached_info
    from PIL import Image, ImageDraw
    R = rows(); W.mkdir(exist_ok=True); (W / "crops").mkdir(exist_ok=True)
    idx = [{"i": i, "sheet": r["sheet"], "name": r["name"]} for i, r in enumerate(R)]
    (W / "index.json").write_text(json.dumps(idx, indent=1, ensure_ascii=False))
    for o in idx:
        p = W / "crops" / f"{o['i']:03d}.jpg"
        if p.exists():
            continue
        b = f"https://iiif.maparchive.vn/iiif/{o['sheet']}"
        try:
            i = _cached_info(b); w, h = i["width"], i["height"]
            fetch_crop(b, 0, 0, int(.42 * w), int(.085 * h), size=1300).save(p, quality=88)
        except Exception as e:
            print("fail", o["name"], e)
    crops = sorted((W / "crops").glob("*.jpg"))
    for m in range(0, len(crops), 6):
        ims = [Image.open(c) for c in crops[m:m + 6]]
        H = sum(im.height for im in ims) + 30 * len(ims)
        sh = Image.new("RGB", (1300, H), "white"); y = 0; d = ImageDraw.Draw(sh)
        for c, im in zip(crops[m:m + 6], ims):
            d.text((5, y + 5), c.stem + "  " + idx[int(c.stem)]["name"], fill=(200, 0, 0)); y += 30
            sh.paste(im, (0, y)); y += im.height
        sh.save(W / f"montage-{m // 6:02d}.jpg", quality=85)
    print(len(idx), "sheets;", len(crops), "crops")


if __name__ == "__main__":
    {"fetch": fetch}[sys.argv[1]]()
