#!/usr/bin/env python3
"""Read the assembly diagram from its full-resolution crop (diagram_fetch_561.py), enlarged 2x,
OCR with local PaddleOCR. Adds 'diagram_lines'/'diagram_boxes' (in diagram-crop pixels) to margin-reads-561.json.
Run with work/ocr/.venv-local-vlm."""
import json, re, sys
from pathlib import Path
import numpy as np
from PIL import Image
from paddleocr import PaddleOCR
D = Path("/Users/airm1/Work/Projects/vietnam-map-archive/work/indochine-100k/diagrams-561")
R = Path("work/indochine-100k/margin-reads-561.json"); reads = json.loads(R.read_text())
ids = json.loads(Path(sys.argv[1]).read_text()); K = 2
ocr = PaddleOCR(text_detection_model_name="PP-OCRv5_mobile_det", text_recognition_model_name="PP-OCRv5_mobile_rec",
                use_doc_orientation_classify=False, use_doc_unwarping=False, use_textline_orientation=False)
for n, sid in ids.items():
    v = reads.get(n)
    if not v or "boxes" not in v or v.get("diagram_src") == "full": continue
    p = D / f"{sid}.jpg"
    if not p.exists(): continue
    crop = Image.open(p).convert("RGB"); crop = crop.resize((crop.width * K, crop.height * K), Image.LANCZOS)
    r = ocr.predict(np.asarray(crop))[0]
    v["diagram_lines"] = list(r["rec_texts"]); v["diagram_src"] = "full"
    v["diagram_boxes"] = [[b[0] / K, b[1] / K, b[2] / K, b[3] / K] for b in r["rec_boxes"].tolist()]  # full-res diagram crop px
    R.write_text(json.dumps(reads, indent=1, ensure_ascii=False)); print(n, v["diagram_lines"], flush=True)
