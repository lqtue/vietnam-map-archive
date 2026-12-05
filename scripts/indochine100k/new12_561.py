#!/usr/bin/env python3
"""The 12 second-edition drafts the old pipeline refused for an unusual catalogue size.
Run from the main checkout root:  python3 <wt>/scripts/indochine100k/new12_561.py fetch
fetch: one half-size picture a sheet, from tiles.maparchive.vn only -> work/indochine-100k/new12-561/. Writes nothing else."""
import json, os, sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[2] / "work/core"))
W = HERE.parents[2] / "work/indochine-100k"
OUT = Path("work/indochine-100k/new12-561")


def sheets():
    d = json.loads((W / "first-325/live.json").read_text())          # holds both editions' rows
    return sorted((r for r in d["second"] if not r["is_georeferenced"]), key=lambda r: r["name"])


def fetch():
    os.environ["VMA_TILES_R2"] = "1"
    import requests
    from vma_core import iiif as T
    real, seen = requests.get, [0]
    def only_tiles(url, **kw):                                        # never the Worker
        assert url.startswith("https://tiles.maparchive.vn/"), f"refused: {url}"
        seen[0] += 1
        return real(url, **kw)
    requests.get = only_tiles
    OUT.mkdir(parents=True, exist_ok=True)
    todo = sheets()
    assert len(todo) == 12, len(todo)
    for i, r in enumerate(todo):
        sid, base = r["id"], r["iiif_image"]
        out = OUT / f"{sid}.jpg"
        if out.exists():
            continue
        assert base.startswith("https://iiif.maparchive.vn/iiif/"), base
        info = T.get_image_info(base)
        im = T.fetch_crop_level0(base, 0, 0, info["width"], info["height"], info["width"] // 2, max_workers=6)
        im.convert("RGB").save(out, quality=88)
        (OUT / f"{sid}.size").write_text(f"{info['width']} {info['height']}")
        print(f"{i + 1}/12 {r['name'].split(' — ')[-1][:34]:34s} scan {info['width']}x{info['height']} | requests so far {seen[0]}", flush=True)
    print("done; requests to the tiles host:", seen[0])


if __name__ == "__main__":
    {"fetch": fetch}[sys.argv[1]]()
