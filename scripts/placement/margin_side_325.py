#!/usr/bin/env python3
"""1st-edition scout: read the margin strips turned 90 and 270 degrees, for the frame labels printed sideways
(K labels on the left and right frames). Colab T4 through the OCR switch. Writes work/indochine-100k/margin-side-325.json
{sheet id: {part: [texts]}}."""
import json
from pathlib import Path
from vma_place import ocr
D = Path("work/indochine-100k/margins-325"); OUT = Path("work/indochine-100k/margin-side-325.json")
R = ocr.read(sorted(D.glob("*.jpg")), settings="margin-side-v1", device="colab", session="vmaside")
out = {}
for p, T in R.items():
    sid, part = Path(p).stem.rsplit("_", 1); out.setdefault(sid, {})[part] = T
OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False)); print("sheets", len(out))
