#!/usr/bin/env python3
"""Bottom-corner crops (SW, SE) for the 1st-edition cell step. Tiles host only, guarded as vma_place.cell_325.fetch().
    VMA_TILES_R2=1 python3 km_bottom_325.py look      # a few sheets, wide box, to design BOX
    VMA_TILES_R2=1 python3 km_bottom_325.py fetch     # all targets, frozen BOX
Crops stay local (km-cells-325/bottom/crops, git-ignored)."""
import json, os, sys, random
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "work/placement")); sys.path.insert(0, str(REPO / "work/core"))
W = REPO / "work/indochine-100k"; OUT = W / "km-cells-325/bottom"
# relative to the corner pixel (dx, dy, w, h). Set after looking at 8 sheets (see the doc).
BOX = {"SW": (-300, -100, 840, 300), "SE": (-540, -100, 840, 300)}

def fetch(box, sids=None, outdir=None, only=("SW", "SE")):
    assert os.environ.get("VMA_TILES_R2") == "1", "set VMA_TILES_R2=1"
    from vma_core import iiif as I
    from vma_place import cell_325 as C
    real, n = I._vma_get, [0]
    def guard(url, *a, **k):
        assert url.startswith("https://tiles.maparchive.vn/"), f"refused: {url}"; n[0] += 1; return real(url, *a, **k)
    I._vma_get = guard
    L = json.loads((W / "first-325/live-after-write-2026-12-07.json").read_text()); base = {s["id"]: s["iiif_image"] for s in L["first"]}
    outdir = Path(outdir or OUT / "crops"); outdir.mkdir(parents=True, exist_ok=True)
    (outdir.parent / ".gitignore").write_text("*\n"); (outdir / ".gitignore").write_text("*\n")
    T = C.targets(("NW", "NE", "SW", "SE")); (OUT / "targets4.json").parent.mkdir(parents=True, exist_ok=True)
    (OUT / "targets4.json").write_text(json.dumps(T, indent=1, ensure_ascii=False))
    for sid, t in T.items():
        if sids is not None and sid not in sids: continue
        info = None
        for c in only:
            x, y = t["crops"][c]; out = outdir / f"{sid}.{c}.jpg"
            if out.exists(): continue
            info = info or I.get_image_info(base[sid]); Wd, H = info["width"], info["height"]
            dx, dy, w, h = box[c]; X0, Y0 = max(0, int(x + dx)), max(0, int(y + dy)); X1, Y1 = min(Wd, int(x + dx + w)), min(H, int(y + dy + h))
            I.fetch_crop_level0(base[sid], X0, Y0, X1 - X0, Y1 - Y0, (X1 - X0) // 2, max_workers=4).convert("RGB").save(out, quality=92)
    print("tile requests", n[0])

if __name__ == "__main__":
    if sys.argv[1] == "look":
        T = json.loads((W / "km-cells-325/targets.json").read_text())
        ids = random.Random(7).sample(sorted(T), 8)
        wide = {"SW": (-400, -250, 1100, 500), "SE": (-700, -250, 1100, 500)}
        fetch(wide, set(ids), W / "km-cells-325/bottom-look/crops"); print(ids)
    else:
        fetch(BOX)
