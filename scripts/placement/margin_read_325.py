#!/usr/bin/env python3
"""1st-edition scout, step 2: local OCR (PaddleOCR PP-OCRv5 mobile, as for the 2nd edition) of each sheet's top and
bottom margin. Resumes. Run with work/ocr/.venv-local-vlm from the vma-indochine root.
Writes work/indochine-100k/margin-reads-325.json keyed by sheet id: {part: {lines, boxes, scores, width, height}}."""
import json
from pathlib import Path
import numpy as np
from PIL import Image
from paddleocr import PaddleOCR
D = Path("work/indochine-100k/margins-325"); OUT = Path("work/indochine-100k/margin-reads-325.json")
done = json.loads(OUT.read_text()) if OUT.exists() else {}
ocr = PaddleOCR(text_detection_model_name="PP-OCRv5_mobile_det", text_recognition_model_name="PP-OCRv5_mobile_rec",
                use_doc_orientation_classify=False, use_doc_unwarping=False, use_textline_orientation=False)
for p in sorted(D.glob("*.jpg")):
    sid, part = p.stem.rsplit("_", 1)
    if part in done.get(sid, {}): continue
    im = Image.open(p).convert("RGB"); w, h = im.size
    r = ocr.predict(np.asarray(im))[0]
    done.setdefault(sid, {})[part] = {"lines": list(r["rec_texts"]), "boxes": [[int(v) for v in b] for b in r["rec_boxes"]],
                                      "scores": [round(float(x), 3) for x in r["rec_scores"]], "width": w, "height": h}
    OUT.write_text(json.dumps(done, indent=1, ensure_ascii=False))
    print(sid[:8], part, len(r["rec_texts"]), flush=True)
