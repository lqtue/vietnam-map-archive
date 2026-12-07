#!/usr/bin/env python3
"""1st edition (series 325): place sheet 22 W, Muong Hun Xieng Hung (W) (record 6b244862, renamed 7 December from
"Cap St. Jacques (E)"). Same steps as the 12 not placed (place-61-325.md): v3 + snap, Tuệ's eye check (else clicks),
corner km read from crops, GCP = frame corner -> printed km, join look.

    VMA_TILES_R2=1 python3 sheet22_325.py fetch    # half-size picture, tiles host only
    python3 sheet22_325.py find | eye | click"""
import json, os, sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
import rest12_325 as rr

SID, NAME = "6b244862-b9c0-4d3c-af24-89f101c50665", "Muong Hun Xieng Hung (W)"
rr.R = rr.ROOT / "sheet22"
rr.nine = lambda: [dict(sheet=SID, name=NAME, half="W")]


def fetch():
    assert os.environ.get("VMA_TILES_R2") == "1"
    import requests
    sys.path.insert(0, str(HERE.parents[2] / "work/core"))
    from vma_core import iiif as T
    get, n = T._vma_get, [0]

    def only(u, *a, **k):
        assert u.startswith("https://tiles.maparchive.vn/"), u
        n[0] += 1
        return get(u, *a, **k)
    T._vma_get = only
    out = rr.W / "pictures" / f"{SID}.jpg"
    base = f"https://iiif.maparchive.vn/iiif/{SID}"
    info = T.get_image_info(base); w, h = info["width"], info["height"]
    st = {}
    im = T.fetch_crop_level0(base, 0, 0, w, h, w // 2, stats=st, max_workers=6)
    assert st.get("coverage") == 1.0, st
    im.convert("RGB").save(out, quality=90)
    (rr.W / "pictures" / f"{SID}.size").write_text(json.dumps([w, h]))
    print(w, h, "requests", n[0])


if __name__ == "__main__":
    {"fetch": fetch, "find": rr.find, "eye": rr.eye, "click": getattr(rr, "click", None)}[sys.argv[1]]()
