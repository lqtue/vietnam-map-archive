#!/usr/bin/env python3
"""1st edition (series 325): the off-grid live sheets not in the v3 test (41) plus the 7 on-grid live sheets whose
saved corners do not make a standard frame (ratio outside 0.744-0.756). Local only.

    python3 offgrid_325.py list      # writes work/indochine-100k/offgrid-325/draw.json (the 48)
    VMA_TILES_R2=1 python3 offgrid_325.py fetch   # half-size pictures, tiles host only (v3_test_325.fetch)"""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v3_test_325 as vt

ROOT = vt.ROOT
O = ROOT / "offgrid-325"
ODD7 = ["Phu - Diên (W)", "Mu-Gia (E)", "Phu - Tinh - Gia (W)", "Song- Khone (E)", "Van - Yên (E)", "Viêt - Trì (W)",
        "Muong- Phine (W)"]


def make_list():
    G = {r["id"]: r for r in json.loads((ROOT / "place-61-325/grid-place.json").read_text())["live_159"]}
    test = {r["sheet"] for r in json.loads((ROOT / "v3-test-325/draw.json").read_text())["sheets"]}
    L = vt.live()["first"]
    rows = [dict(sheet=s["id"], name=s["name"], why="off grid") for s in L
            if s["id"] in G and G[s["id"]]["worst_km"] > 0.5 and s["id"] not in test]
    rows += [dict(sheet=s["id"], name=s["name"], why="on grid, odd saved frame") for s in L if s["name"] in ODD7]
    O.mkdir(parents=True, exist_ok=True)
    (O / "draw.json").write_text(json.dumps(dict(sheets=rows), indent=1, ensure_ascii=False))
    print(len(rows), sum(r["why"] == "off grid" for r in rows))


if __name__ == "__main__":
    vt.T, vt.PICS = O, O / "pictures"
    {"list": make_list, "fetch": vt.fetch}[sys.argv[1]]()
