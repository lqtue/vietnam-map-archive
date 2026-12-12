#!/usr/bin/env python3
"""Split merged diagram boxes that hold several numbers into unit cells and OCR each cell (local PaddleOCR).
A box spanning k columns or m rows (from its size in box units) whose read holds two or more numbers is replaced by its
k x m unit cells. Updates work/indochine-100k/diagram-box-reads-561.json in place (old file kept as .presplit.json).
Run with work/ocr/.venv-local-vlm."""
import json, re, shutil
from pathlib import Path
import numpy as np
from PIL import Image
from paddleocr import PaddleOCR
D = Path("/Users/airm1/Work/Projects/vietnam-map-archive/work/indochine-100k/diagrams-561")
F = Path("work/indochine-100k/diagram-box-reads-561.json")
IDS = json.loads((Path(__file__).resolve().parents[2] / "work/placement/inputs/margin-ids-561.json").read_text())
R = json.loads(F.read_text())
bak = F.with_suffix(".presplit.json")
if not bak.exists(): shutil.copy(F, bak)
ocr = PaddleOCR(text_detection_model_name="PP-OCRv5_mobile_det", text_recognition_model_name="PP-OCRv5_mobile_rec",
                use_doc_orientation_classify=False, use_doc_unwarping=False, use_textline_orientation=False)
def multi(t): return len(re.findall(r"\d{2,3}", t or "")) >= 2 or len(re.sub(r"\D", "", t or "")) >= 5
n_split = 0
for name, B in R.items():
    if not any(max(b["w_units"], b["h_units"]) >= 1.7 and multi(b.get("text")) for b in B): continue
    a = np.asarray(Image.open(D / f"{IDS[name]}.jpg").convert("RGB")); out = []
    for b in B:
        k, m = max(1, round(b["w_units"])), max(1, round(b["h_units"]))
        if not (max(b["w_units"], b["h_units"]) >= 1.7 and multi(b.get("text"))): out.append(b); continue
        x0, y0, x1, y1 = b["bbox"]; cw, ch = (x1 - x0) / k, (y1 - y0) / m
        for i in range(k):
            for j in range(m):
                bb = [int(x0 + i * cw), int(y0 + j * ch), int(x0 + (i + 1) * cw), int(y0 + (j + 1) * ch)]
                c = a[bb[1] + 3:bb[3] - 3, bb[0] + 3:bb[2] - 3]
                im = Image.fromarray(c).resize((c.shape[1] * 3, c.shape[0] * 3), Image.LANCZOS)
                im = np.pad(np.asarray(im), ((30, 30), (30, 30), (0, 0)), constant_values=240)
                t = " ".join(ocr.predict(im)[0]["rec_texts"])
                out.append({**b, "bbox": bb, "dc": b["dc"] + i - (k - 1) / 2, "dr": b["dr"] + j - (m - 1) / 2,
                            "w_units": b["w_units"] / k, "h_units": b["h_units"] / m, "text": t, "split_from": b.get("text")})
        n_split += 1
    R[name] = out
F.write_text(json.dumps(R, indent=1, ensure_ascii=False)); print("split", n_split)
