#!/usr/bin/env python3
"""OCR each box of each assembly diagram (boxes from diagram_boxes.py; local PaddleOCR, 3x enlarged).
Writes work/indochine-100k/diagram-box-reads-561.json. Run with work/ocr/.venv-local-vlm: python <this> <name->id json>"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))
from diagram_boxes import boxes
from paddleocr import PaddleOCR
D = Path("/Users/airm1/Work/Projects/vietnam-map-archive/work/indochine-100k/diagrams-561")
OUT = Path("work/indochine-100k/diagram-box-reads-561.json")
done = json.loads(OUT.read_text()) if OUT.exists() else {}
ids = json.loads(Path(sys.argv[1]).read_text())
ocr = PaddleOCR(text_detection_model_name="PP-OCRv5_mobile_det", text_recognition_model_name="PP-OCRv5_mobile_rec",
                use_doc_orientation_classify=False, use_doc_unwarping=False, use_textline_orientation=False)
for n, sid in ids.items():
    p = D / f"{sid}.jpg"
    if n in done or not p.exists(): continue
    a = np.asarray(Image.open(p).convert("RGB")); B = boxes(a)
    for b in B:
        x0, y0, x1, y1 = b["bbox"]; c = a[y0 + 2:y1 - 2, x0 + 2:x1 - 2]
        if c.size == 0: b["text"] = ""; continue
        im = Image.fromarray(c).resize((c.shape[1] * 3, c.shape[0] * 3), Image.LANCZOS)
        im = np.pad(np.asarray(im), ((30, 30), (30, 30), (0, 0)), constant_values=240)
        b["text"] = " ".join(ocr.predict(im)[0]["rec_texts"])
    done[n] = B; OUT.write_text(json.dumps(done, indent=1, ensure_ascii=False)); print(n, len(B), flush=True)
