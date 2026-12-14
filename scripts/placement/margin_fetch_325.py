#!/usr/bin/env python3
"""1st-edition scout, step 1: fetch the top and bottom margins of every 1st-edition sheet (tile host only).
The top strip holds title, sheet number and the small diagram; the bottom strip the survey and printing notes.
  PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/placement/margin_fetch_325.py plan
  VMA_TILES_R2=1 PYTHONPATH=... python3 scripts/placement/margin_fetch_325.py fetch
Writes work/indochine-100k/margins-325/<sheet id>_{top,bottom}.jpg (third-party scans: local only, git-ignored)."""
import json, os, sys
from pathlib import Path
from vma_place import route_325 as R
from vma_place import tiles as TL

OUT = Path(__file__).resolve().parents[2] / "work/indochine-100k/margins-325"
SIZE = 2400

def crops():
    out = []
    for s in R.sheets().values():
        a = s["audit"]; sid = next(v["sid"] for v in a.values())
        pt = {c: (v.get("new") or v.get("live")) for c, v in a.items()}
        if any(pt.get(c) is None for c in ("NW", "NE", "SW", "SE")): continue
        base = "https://iiif.maparchive.vn/iiif/" + sid
        info = TL._info(base, TL.cache_dir())
        Wd, Hd = (info["width"], info["height"]) if info else (None, None)
        x0 = max(0, int(min(pt["NW"][0], pt["SW"][0])) - 500)
        x1 = int(max(pt["NE"][0], pt["SE"][0])) + 500
        if Wd: x1 = min(Wd, x1)
        ytop = int(min(pt["NW"][1], pt["NE"][1])) + 150
        ybot = max(0, int(max(pt["SW"][1], pt["SE"][1])) - 150)
        out.append((s["name"], sid, base, "top", (base, x0, 0, x1 - x0, ytop, SIZE, "default")))
        if Hd: out.append((s["name"], sid, base, "bottom", (base, x0, ybot, x1 - x0, Hd - ybot, SIZE, "default")))
        else: out.append((s["name"], sid, base, "bottom", None))
    return out

def main():
    C = crops()
    if sys.argv[1] == "plan":
        p = TL.plan([c[4] for c in C if c[4]], crop_cache=False)
        print({k: v for k, v in p.items() if k != "tile_urls"}, "sheets", len({c[1] for c in C}), "bottom crops without info", sum(1 for c in C if not c[4]))
        return
    assert os.environ.get("VMA_TILES_R2") == "1"
    sys.path.insert(0, "/Users/airm1/Work/Projects/vietnam-map-archive/work/ocr/scripts")
    import iiif_tiles as T
    OUT.mkdir(exist_ok=True); (OUT / ".gitignore").write_text("*\n")
    for name, sid, base, part, crop in C:
        p = OUT / f"{sid}_{part}.jpg"
        if p.exists(): continue
        if crop is None: continue                 # no info.json on disk: the plan reports these
        b, x, y, w, h, n, q = crop
        im = T.fetch_crop_level0(b, x, y, w, h, n, max_workers=4)
        im.save(p, quality=85); print(name, part, im.size, flush=True)

if __name__ == "__main__":
    main()
