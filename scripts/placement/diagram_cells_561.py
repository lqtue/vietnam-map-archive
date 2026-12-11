#!/usr/bin/env python3
"""Read the 3x3 assembly diagram box by box: find its ruled lines in the full-resolution crop (dark-pixel projections),
then OCR each box alone (local PaddleOCR). Adds 'cells' {"dc,dr": [number, bis, half] or null} to margin-reads-561.json.
Run with work/ocr/.venv-local-vlm: python <this> <name->id json>"""
import json, re, sys
from pathlib import Path
import numpy as np
from PIL import Image
from paddleocr import PaddleOCR
D = Path("/Users/airm1/Work/Projects/vietnam-map-archive/work/indochine-100k/diagrams-561")
R = Path("work/indochine-100k/margin-reads-561.json"); reads = json.loads(R.read_text())
ids = json.loads(Path(sys.argv[1]).read_text())
ocr = PaddleOCR(text_detection_model_name="PP-OCRv5_mobile_det", text_recognition_model_name="PP-OCRv5_mobile_rec",
                use_doc_orientation_classify=False, use_doc_unwarping=False, use_textline_orientation=False)
FIX = str.maketrans({"I": "1", "l": "1", "|": "1", "O": "0", "o": "0"})

def lines(prof, lo, hi):
    """Positions of 4 ruled lines with near-equal spacing lo..hi px, from a dark-pixel projection."""
    t = 0.45 * prof.max(); pk = []
    for i in np.where(prof > t)[0]:
        if pk and i - pk[-1][-1] <= 3: pk[-1].append(i)
        else: pk.append([i])
    c = [float(np.mean(p)) for p in pk]
    best = None
    for i in range(len(c)):
        for j in range(i + 1, len(c)):
            s = (c[j] - c[i]) / 3
            if not lo <= s <= hi: continue
            sel = [min(c, key=lambda x: abs(x - (c[i] + k * s))) for k in range(4)]
            err = max(abs(sel[k] - (c[i] + k * s)) for k in range(4))
            if err < 0.12 * s and (best is None or err < best[0]): best = (err, sel)
    return best and best[1]

def grid(a):
    dark = (a.mean(2) < 120)
    h, w = dark.shape
    xs = lines(dark[: int(h * .8)].sum(0).astype(float), 45, 160)
    if not xs: return None
    x0, x3 = int(xs[0]) - 3, int(xs[3]) + 3
    ys = lines(dark[:, x0:x3].sum(1).astype(float), 45, 160)
    return (xs, ys) if ys else None

for n, sid in ids.items():
    v = reads.get(n); p = D / f"{sid}.jpg"
    if not v or not p.exists() or "cells" in v: continue
    a = np.asarray(Image.open(p).convert("RGB")); G = grid(a)
    if not G: v["cells"] = None; v["cells_note"] = "no 3x3 grid found"; R.write_text(json.dumps(reads, indent=1, ensure_ascii=False)); print(n, None, flush=True); continue
    xs, ys = G; cells = {}
    for r in range(3):
        for c in range(3):
            box = a[int(ys[r]) + 5:int(ys[r + 1]) - 4, int(xs[c]) + 5:int(xs[c + 1]) - 4]
            big = np.asarray(Image.fromarray(box).resize((box.shape[1] * 2, box.shape[0] * 2), Image.LANCZOS))
            big = np.pad(big, ((20, 20), (20, 20), (0, 0)), constant_values=245)
            txt = " ".join(ocr.predict(big)[0]["rec_texts"]).translate(FIX)
            m = re.search(r"(\d{1,3})\s*(b?)", txt); hm = re.search(r"([WE])\s*\.?\s*$|([WE])", txt.replace("w", "W"))
            cells[f"{c - 1},{r - 1}"] = [int(m.group(1)), bool(m.group(2)), (hm.group(1) or hm.group(2)) if hm else None, txt] if m else [None, False, None, txt]
    v["cells"] = cells; R.write_text(json.dumps(reads, indent=1, ensure_ascii=False))
    print(n, {k: x[:3] for k, x in cells.items()}, flush=True)
