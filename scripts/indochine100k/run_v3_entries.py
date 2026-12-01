"""Cache frozen v3 read entries (chains + scores) for every harvested crop, for the sheet gate (tick-sheet-gate.md).
work/ocr/.venv-train/bin/python run_v3_entries.py <tick-harvest-all dir> <entries.json>   (NN_WEIGHTS=tick-nn3/weights.pt)
Local, no fetch. Resumes from the out file. Does not decide accepts; sheet_gate.py does."""
import csv, json, os, sys
from pathlib import Path
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))
from tick_nn import load
from tick_v3 import read_lex_v3

harvest, out = Path(sys.argv[1]), Path(sys.argv[2])
rows, seen = [], set()
for f in sorted(harvest.glob("attempts*.csv")):
    for r in csv.DictReader(f.open()):
        c = r["crop"]
        if c and c not in seen and (harvest / "crops" / c).exists():
            seen.add(c); rows.append(r)
res = json.loads(out.read_text()) if out.exists() else {}
net = load(os.environ["NN_WEIGHTS"])
for k, r in enumerate(rows):
    if r["crop"] not in res:
        res[r["crop"]] = read_lex_v3(Image.open(harvest / "crops" / r["crop"]), r["axis"], net)
    if k % 300 == 0:
        out.write_text(json.dumps(res)); print(k, len(rows), flush=True)
out.write_text(json.dumps(res)); print("done", len(res))
