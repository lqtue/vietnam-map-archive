#!/usr/bin/env python3
"""Read the 1st-edition margin strips not yet read, on a Colab T4 through the OCR switch (settings margin-v1, the same
models as margin_read_325.py). Merges into margin-reads-325.json with the device recorded per strip."""
import json
from pathlib import Path
from vma_place import ocr
D = Path("work/indochine-100k/margins-325"); OUT = Path("work/indochine-100k/margin-reads-325.json")
done = json.loads(OUT.read_text()) if OUT.exists() else {}
for sid, parts in done.items():
    for v in parts.values(): v.setdefault("device", "cpu")
todo = [p for p in sorted(D.glob("*.jpg")) if p.stem.rsplit("_", 1)[1] not in done.get(p.stem.rsplit("_", 1)[0], {})]
print("to read", len(todo), flush=True)
R = ocr.read(todo, settings="margin-v1", device="colab", session="vmamargin")
for p, v in R.items():
    sid, part = Path(p).stem.rsplit("_", 1)
    done.setdefault(sid, {})[part] = dict(v, device="gpu")
OUT.write_text(json.dumps(done, indent=1, ensure_ascii=False))
print("strips", sum(len(v) for v in done.values()))
