#!/usr/bin/env python3
"""Evaluate frame325 / label_boxes_v3 locally (no network). Writes work/indochine-100k/frame325-eval.json and prints it.
Needs work/indochine-100k/frame325-results.json (frame325.py run) and the gate's v2 crop record
tick-325-lon-v2/boxes.json (main checkout; read for box geometry only, no reader output is used).
Run with the main checkout's venv: work/ocr/.venv/bin/python scripts/indochine100k/eval_frame325.py"""
import collections
import hashlib
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import frame325 as F
from indochine325_labels import label_boxes_v2, clip

REPO = F.REPO
MAIN = Path("/Users/airm1/Work/Projects/vietnam-map-archive")
TILE = 256
cache = MAIN / ".tile_cache/ocr"
PROBLEM = {"corner": [85, 96, 216], "mismatch": [4, 61, 83, 120, 202, 287], "none": [31, 86, 229, 284]}


def tiles(box, W, H):
    x0, y0, x1, y1 = clip(box, W, H)
    return [(tx, ty, min(TILE, W - tx), min(TILE, H - ty))
            for ty in range(y0 // TILE * TILE, y1, TILE) for tx in range(x0 // TILE * TILE, x1, TILE)]


def tile_key(sheet, t):
    tx, ty, tw, th = t
    url = f"https://iiif.maparchive.vn/iiif/{sheet}/{tx},{ty},{tw},{th}/{tw},{th}/0/default.jpg"
    return cache / f"l0_{hashlib.md5(url.encode()).hexdigest()}.jpg"


def main():
    res_all = json.loads((REPO / "work/indochine-100k/frame325-results.json").read_text())
    out = {}
    # a. all sheets
    reasons = collections.Counter()
    for v in res_all.values():
        for r in (v.get("reasons") or ([v["reason"]] if not v["pass"] else [])):
            reasons[r.split(": ", 1)[-1] if r.startswith("side ") else r] += 1
    out["a_sheets"] = len(res_all)
    out["a_pass"] = sum(v["pass"] for v in res_all.values())
    out["a_pass_without_bc_check"] = sum(bool(v.get("pass_without_bc_check")) for v in res_all.values())
    out["a_reasons_sheets_hit"] = dict(reasons)
    # b. gate crops
    boxes = {x["i"]: x for x in json.loads((MAIN / "work/indochine-100k/tick-325-lon-v2/boxes.json").read_text())}
    lab = {x["i"]: x for x in json.loads((REPO / "work/indochine-100k/tick-labels-325-blind300.json").read_text())}
    rows = []
    n_v2cache = tot_v2 = tot_v3 = new_v3 = 0
    new_tiles = set(); v2_tiles = set()
    for i, b in boxes.items():
        o = lab[i]
        res, im = F.load_sheet(o["sheet"])
        W, H = res["size"]
        fr = res_all[o["sheet"]]
        v2 = tuple(clip(dict(label_boxes_v2(res)[o["name"]])[o["side"]], W, H))
        assert list(v2) == b["box"], (i, v2, b["box"])
        v3d, used = F.label_boxes_v3(res, fr, im)
        row = dict(i=i, sheet=o["sheet"][:8], name=o["name"], side=o["side"], frame_pass=fr["pass"],
                   frame_pass_without_bc=bool(fr.get("pass_without_bc_check")), used=used.get(o["name"]))
        if used.get(o["name"]) == "v3":
            v3 = tuple(clip(dict(v3d[o["name"]])[o["side"]], W, H))
            ix = max(0, min(v2[2], v3[2]) - max(v2[0], v3[0])) * max(0, min(v2[3], v3[3]) - max(v2[1], v3[1]))
            a2, a3 = (v2[2] - v2[0]) * (v2[3] - v2[1]), (v3[2] - v3[0]) * (v3[3] - v3[1])
            row.update(v2=v2, v3=v3, v3_area_over_v2=round(a3 / a2, 3), v3_inside_v2=round(ix / a3, 3),
                       dx_centre=round((v3[0] + v3[2]) / 2 - (v2[0] + v2[2]) / 2), dy_centre=round((v3[1] + v3[3]) / 2 - (v2[1] + v2[3]) / 2))
            t3 = tiles(v3, W, H)
            for t in t3:
                if not tile_key(o["sheet"], t).exists():
                    new_tiles.add((o["sheet"],) + t)
        rows.append(row)
        v2_tiles.update((o["sheet"],) + t for t in tiles(v2, W, H))
        # tick spacing (px) on this side for the shift check
        c = fr.get("corners")
        if c and used.get(o["name"]) == "v3":
            wpx = math.hypot(c["NE"][0] - c["NW"][0], c["NE"][1] - c["NW"][1])
            sp = 0.2 * 0.9 / (res["box"]["east"] - res["box"]["west"]) * wpx
            row["tick_spacing_px"] = round(sp)
            row["dx_in_spacings"] = round(row["dx_centre"] / sp, 3)
    out["b_rows"] = rows
    v3rows = [r for r in rows if r["used"] == "v3"]
    out["b_n_crops"] = len(rows)
    out["b_n_v3"] = len(v3rows)
    out["b_n_frame_pass"] = sum(r["frame_pass"] for r in rows)
    out["b_n_frame_pass_without_bc"] = sum(r["frame_pass_without_bc"] for r in rows)
    out["b_v3_area_over_v2_mean"] = round(sum(r["v3_area_over_v2"] for r in v3rows) / max(1, len(v3rows)), 3)
    out["b_v3_inside_v2_mean"] = round(sum(r["v3_inside_v2"] for r in v3rows) / max(1, len(v3rows)), 3)
    out["b_problem"] = {k: [r for r in rows if r["i"] in v] for k, v in PROBLEM.items()}
    # c. refetch estimate
    sizes = [p.stat().st_size for p in cache.glob("l0_*.jpg")]
    mean_kb = sum(sizes) / len(sizes) / 1024
    out["c_v2_tiles_unique"] = len(v2_tiles)
    out["c_v3_new_tiles_unique_not_in_cache"] = len(new_tiles)
    out["c_v2_tiles_in_cache"] = sum(1 for t in v2_tiles if tile_key(t[0], t[1:]).exists())
    out["c_mean_tile_kb"] = round(mean_kb, 1)
    out["c_v3_new_tiles_mb"] = round(len(new_tiles) * mean_kb / 1024, 2)
    (REPO / "work/indochine-100k/frame325-eval.json").write_text(json.dumps(out, indent=1))
    skip = {"b_rows", "b_problem"}
    print(json.dumps({k: v for k, v in out.items() if k not in skip}, indent=1))
    for k, v in out["b_problem"].items():
        print(k)
        for r in v:
            print("  ", {a: r[a] for a in r if a in ("i", "sheet", "frame_pass", "frame_pass_without_bc", "used", "dx_centre", "dy_centre", "dx_in_spacings", "v3_inside_v2", "v3_area_over_v2")})


if __name__ == "__main__":
    main()
