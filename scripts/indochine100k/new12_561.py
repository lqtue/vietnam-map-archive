#!/usr/bin/env python3
"""The 12 second-edition drafts the old pipeline refused for an unusual catalogue size.
Run from the main checkout root:  python3 <wt>/scripts/indochine100k/new12_561.py fetch
fetch: one half-size picture a sheet, from tiles.maparchive.vn only -> work/indochine-100k/new12-561/. Writes nothing else."""
import json, os, sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2] / "work/core")]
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


def corners():
    """The frozen finder on the half pictures enlarged twice; seeds read by eye (new12-corner-seeds.json)."""
    import numpy as np
    from PIL import Image
    import refine_corner_561 as F
    seeds = json.loads((W / "new12-corner-seeds.json").read_text())["seeds"]
    win = OUT / "win"
    win.mkdir(exist_ok=True)
    F.WIN, F.stored = win, lambda s: seeds[s]
    out = {}
    for sid, cs in seeds.items():
        im = Image.open(OUT / f"{sid}.jpg").convert("RGB")
        out[sid] = {}
        for c, (x, y) in cs.items():
            hx, hy = x // 2 - 150, y // 2 - 150
            im.crop((hx, hy, hx + 300, hy + 300)).resize((600, 600), Image.LANCZOS).save(win / f"{sid}_{c}.png")
            (win / f"{sid}_{c}.json").write_text(json.dumps([2 * hx, 2 * hy]))
            px, why = F.refine_one(sid, c)
            out[sid][c] = {"px": [round(float(v), 1) for v in px], "why": why, "from_seed_px": round(float(np.hypot(px[0] - x, px[1] - y)), 1)}
    (W / "new12-corners.json").write_text(json.dumps(out, indent=1))
    S, names = 300, {r["id"]: r["name"].split(" — ")[-1][:28] for r in sheets()}
    from PIL import ImageDraw
    for n in range(3):
        ids = list(seeds)[4 * n:4 * n + 4]
        board = Image.new("RGB", (4 * (S + 6), len(ids) * (S + 22)), "black")
        d = ImageDraw.Draw(board)
        for row, sid in enumerate(ids):
            d.text((6, row * (S + 22) + 4), f"{names[sid]}  NW NE SE SW", fill="white")
            for k, c in enumerate(("NW", "NE", "SE", "SW")):
                x0, y0 = json.loads((win / f"{sid}_{c}.json").read_text())
                px, py = out[sid][c]["px"]
                cx, cy = int(px - x0), int(py - y0)
                tile = Image.open(win / f"{sid}_{c}.png").crop((cx - 50, cy - 50, cx + 50, cy + 50)).resize((S, S), Image.NEAREST)
                td = ImageDraw.Draw(tile)
                for a, b in (((150, 110), (150, 140)), ((150, 160), (150, 190)), ((110, 150), (140, 150)), ((160, 150), (190, 150))):
                    td.line([a, b], fill=(255, 0, 255))
                board.paste(tile, (k * (S + 6), row * (S + 22) + 20))
        board.save(OUT / f"check-corners-{n}.png")
    far = {s[:8]: {c: v["from_seed_px"] for c, v in d.items() if v["from_seed_px"] > 25} for s, d in out.items()}
    print("corners:", sum(len(v) for v in out.values()), "| moved more than 25 px from the seed:", {k: v for k, v in far.items() if v})


if __name__ == "__main__":
    {"fetch": fetch, "corners": corners}[sys.argv[1]]()
