"""Run v4s (v3 thresholds tau 3, g -1 for ordinary candidates; tau_s 6, g_s -0.5 for joined stacked ones; no whole-grade form) on every harvested tick crop. Free, local.

work/ocr/.venv-train/bin/python run_v3_all.py <tick-harvest-all dir> <out.json>   (NN_WEIGHTS=tick-nn3/weights.pt)
Per crop: accepted (v3 accepts the pipeline's expected tick) and group: "test" if the sheet has a crop in any blind
or dev label file (never trained or calibrated on), else "train_val" (sheets the model learned from: not independent).
Output is candidates, not verified placements: the gate bound (gate 3: 0 of 299 false accepts, upper 1.00%) is on
test-sheet crops only. Resumes from the out file."""
import csv, json, os, sys
from pathlib import Path
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))
from tick_nn import load
from tick_v4 import read_lex_v4
from tick_score_v2 import pairs

ROOT = Path(__file__).resolve().parents[2] / "work/indochine-100k"
harvest, out = Path(sys.argv[1]), Path(sys.argv[2])
labs = [f"tick-labels-sample60{s}.json" for s in ("", "b", "c", "d")] + \
       ["tick-labels-blind300.json", "tick-labels-blind300-2.json", "tick-labels-blind300-3.json"]
test = {o["crop"][:36] for f in labs for o in json.loads((ROOT / f).read_text())}
rows, seen = [], set()
for f in sorted(harvest.glob("attempts*.csv")):
    for r in csv.DictReader(f.open()):
        c = r["crop"]
        if c and c not in seen and (harvest / "crops" / c).exists():
            seen.add(c); rows.append(r)
res = json.loads(out.read_text()) if out.exists() else {}
net = load(os.environ["NN_WEIGHTS"])
for k, r in enumerate(rows):
    if r["crop"] in res:
        continue
    e = read_lex_v4(Image.open(harvest / "crops" / r["crop"]), r["axis"], net)
    res[r["crop"]] = {"map_id": r["map_id"], "name": r["name"], "axis": r["axis"], "target": float(r["target"]),
                      "group": "test" if r["map_id"] in test else "train_val",
                      "accepted": any(a >= (6.0 if c["joined"] else 3.0) and b >= (-0.5 if c["joined"] else -1.0)
                                for (a, b), c in zip(pairs(e, float(r["target"]), False), e["chains"]))}
    if k % 200 == 0:
        out.write_text(json.dumps(res)); print(k, len(rows), flush=True)
out.write_text(json.dumps(res)); print("done", len(res))
