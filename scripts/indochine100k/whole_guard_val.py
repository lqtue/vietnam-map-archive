"""Read the validation crops (and their label-erased copies) once with read_lex_g, cache entries with guard features.

work/ocr/.venv-train/bin/python whole_guard_val.py <weights.pt> <out.json> <harvest dir> [...]   (from the main checkout)
Same crops as calibrate_nn_v2.py (val_rows). Masked copy = masked_v2 on the enhanced crop. No labels, no network."""
import json
import sys
from pathlib import Path

from PIL import Image

from calibrate_nn import val_rows
from tick_nn import load
from tick_score_v2 import masked_v2
from tick_v3 import enhance_im
from tick_whole_guard import read_lex_g

net = load(sys.argv[1])
rows = []
for p, axis, target, mid in val_rows(sys.argv[3:]):
    enh = enhance_im(Image.open(p))
    e = read_lex_g(enh, axis, net)
    m = read_lex_g(masked_v2(enh, axis), axis, net) if e["chains"] else None
    rows.append({"crop": str(p), "axis": axis, "target": target, "sheet": mid, "read": e, "masked": m})
Path(sys.argv[2]).write_text(json.dumps(rows))
print(len(rows), "val crops,", sum(r["masked"] is not None for r in rows), "masked units")
