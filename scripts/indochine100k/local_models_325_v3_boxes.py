"""Test 1, stage B: frozen v3 on the PP-OCRv5 boxes (run in work/ocr/.venv-train, cwd = main checkout's indochine-100k).
For each crop: A_box = values v3 accepts on any box (window rule, tau 3, guard -1) from the universe U.
Writes local-models-325/paddle-v3-boxes.json: crop -> {"box": [...], "per_box": [...]}."""
import json
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, "/Users/airm1/Work/Projects/vma-indochine/scripts/indochine100k")
import local_models_325 as L  # noqa: E402
from local_models_325_v3 import v3_accepts, TAU, G, WIN  # noqa: E402
from tick_nn import load  # noqa: E402
from tick_v3 import read_lex_v3  # noqa: E402
from tick_score_v2 import accept_v2  # noqa: E402

net = load("tick-nn3/weights.pt")
pad = json.loads((L.OUT / "paddle-det-rec.json").read_text())
rows = L.universe(L.crop_set())
out = {}
for r in rows:
    per = []
    for b in pad[r["crop"]]["boxes"]:
        e = read_lex_v3(Image.open(b["file"]), r["axis"], net)
        per.append([v for v in r["U"] if abs(v - r["target"]) <= WIN + 1e-9 and accept_v2(e, v, TAU, G, whole=False)])
    out[r["crop"]] = {"per_box": per, "box": sorted({v for p in per for v in p})}
(L.OUT / "paddle-v3-boxes.json").write_text(json.dumps(out, indent=0))
print("done", len(out))
