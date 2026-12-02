"""Tesseract per candidate chain (v2 step 1). Run with work/ocr/.venv from the main checkout:
  PYTHONPATH=<this dir> work/ocr/.venv/bin/python tick_tess_v2.py <out.json> [limit]
For every non-test crop (both harvests) and each of the top 3 candidates_v2 chains: the chain's box and
the votes of Tesseract (tick_reader._votes) on the chain region, with room below for a second line.
No network. Training sheets and validation sheets are both read (validation is needed for its label-only accuracy);
the hand-labelled test sheets are skipped."""
import csv, json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image, ImageOps
import tick_locate
from tick_nn_v2 import candidates_v2
import tick_reader

ROOT = Path(__file__).resolve().parents[2]
LABEL_FILES = [ROOT / f"work/indochine-100k/tick-labels-sample60{s}.json" for s in ("", "b", "c", "d")]
import os
HARV = ([Path(d) for d in os.environ["TESS_HARV"].split(":")] if os.environ.get("TESS_HARV")  # e.g. the series-325 train half
        else [Path("work/indochine-100k/tick-harvest"), Path("work/indochine-100k/tick-harvest-all")])


def rows():
    held = {o["crop"][:36] for f in LABEL_FILES for o in json.loads(f.read_text())}
    seen = set()
    for d in HARV:
        for f in sorted(d.glob("attempts*.csv")):
            for r in csv.DictReader(f.open()):
                p = d / "crops" / r["crop"] if r.get("crop") else None
                if p and p.exists() and r["map_id"] not in held and str(p) not in seen:
                    seen.add(str(p)); yield str(p), r["axis"], float(r["target"]), r["map_id"]


def one(a):
    p, axis, target, mid = a
    g = np.array(Image.open(p).convert("L"))
    out = []
    for ch in candidates_v2(g, axis):
        x0, y0, x1, y1 = tick_locate.box(ch)
        pad = int((y1 - y0) * 0.7); ext = int((y1 - y0) * 1.5)
        crop = Image.fromarray(g[max(0, y0 - pad):y1 + pad + ext, max(0, x0 - pad):x1 + pad])
        full, whole = tick_reader._votes(ImageOps.expand(ImageOps.autocontrast(crop), 20, 255), axis, True)
        out.append({"box": [x0, y0, x1, y1], "chain": [list(b) for b in ch],
                    "full": {str(k): v for k, v in full.items()}, "whole": {str(k): v for k, v in whole.items()}})
    return {"crop": p, "axis": axis, "target": target, "map_id": mid, "chains": out}


if __name__ == "__main__":
    todo = list(rows())
    if len(sys.argv) > 2:
        todo = todo[:int(sys.argv[2])]
    with ProcessPoolExecutor(8) as ex:
        res = list(ex.map(one, todo, chunksize=8))
    Path(sys.argv[1]).write_text(json.dumps(res))
    print(len(res), "crops")
