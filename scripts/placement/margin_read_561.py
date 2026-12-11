#!/usr/bin/env python3
"""Read the whole top margin (sheet number, diagram, lineage notes); parse the printed sheet number from each top margin with local PaddleOCR (PP-OCRv5 mobile). Rule: PLAN-100k.md
'Margin witness'. Run with work/ocr/.venv-local-vlm. Writes work/indochine-100k/margin-reads-561.json (text lines + parse)."""
import json, re, sys
from pathlib import Path
import numpy as np
from PIL import Image
from paddleocr import PaddleOCR
D = Path("/Users/airm1/Work/Projects/vietnam-map-archive/work/indochine-100k/margins-561")
OUT = Path("work/indochine-100k/margin-reads-561.json")
ids = json.loads(Path(sys.argv[1]).read_text())
done = json.loads(OUT.read_text()) if OUT.exists() else {}
ocr = None if "--parse-only" in sys.argv else PaddleOCR(text_detection_model_name="PP-OCRv5_mobile_det", text_recognition_model_name="PP-OCRv5_mobile_rec",
                use_doc_orientation_classify=False, use_doc_unwarping=False, use_textline_orientation=False)
PAT = re.compile(r"N\s*[°º•·:=?.!oO0]?\s*([0-9IlOo]{1,3})\s*(b|bis)?\s*([WE])?(?![0-9a-z])")
FIX = str.maketrans({"I": "1", "l": "1", "O": "0", "o": "0"})
def parse(lines):
    for t in lines:
        mi = re.search(r"IND[O0]", t, re.I)
        if mi:
            k = t.upper().rfind("N", mi.end())        # the N of N° after INDOCHINE ... F^lle
            m = PAT.search(t[k:]) if k >= 0 else None
            if m:
                num = m.group(1).translate(FIX)
                if num.isdigit() and 1 <= int(num) <= 300:
                    return {"number": int(num), "b": bool(m.group(2)), "half": m.group(3), "from": t}
    return None
for name, sid in ids.items():
    if name in done and "boxes" in done[name]:
        done[name]["parsed"] = parse(done[name]["lines"]); continue
    p = D / f"{sid}.jpg"
    if not p.exists(): continue                                         # not fetched yet
    im = Image.open(p).convert("RGB"); w, h = im.size
    r = ocr.predict(np.asarray(im))[0]                                 # whole top margin: number, diagram, lineage
    boxes = [[int(v) for v in b] for b in r["rec_boxes"]]
    lines = list(r["rec_texts"])
    done[name] = {"lines": lines, "boxes": boxes, "scores": [round(float(x), 3) for x in r["rec_scores"]],
                  "width": w, "parsed": parse(lines)}
    OUT.write_text(json.dumps(done, indent=1, ensure_ascii=False))
    print(name, done[name]["parsed"], flush=True)
