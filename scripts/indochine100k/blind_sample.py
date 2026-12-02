"""Draw the blind label sample: 300 crops on the held-out test sheets, none labelled before.

python3 blind_sample.py <tick-harvest-all dir>   ->   work/indochine-100k/tick-labels-blind300.json
python3 blind_sample.py <tick-harvest-all dir> 2  ->   work/indochine-100k/tick-labels-blind300-2.json (gate 2: seed
        20261206, crops in any earlier label file left out)

Pool: every cropped tick in tick-harvest-all whose sheet holds a hand-labelled crop (the 179 test
sheets, never trained on or calibrated on) and whose crop is not already in a label file.
No reader output is used, so the draw cannot favour easy crops. Seeded. At most 2 crops per sheet:
one from every sheet in a shuffled order, then a second from sheets in that order until 300.
The page (label_page.py) shows each crop by its index only; target and file name stay hidden.
"""
import csv
import json
import random
import sys
from pathlib import Path

SEED, N, PER_SHEET = 20261205, 300, 2
ROOT = Path(__file__).resolve().parents[2] / "work/indochine-100k"
OLD = [ROOT / f"tick-labels-sample60{s}.json" for s in ("", "b", "c", "d")]
OUT = ROOT / "tick-labels-blind300.json"
ROUND2 = len(sys.argv) > 2 and sys.argv[2] == "2"
if ROUND2:
    SEED, OLD, OUT = 20261206, OLD + [OUT], ROOT / "tick-labels-blind300-2.json"
if len(sys.argv) > 2 and sys.argv[2] == "3":  # gate 3: every earlier blind set left out
    SEED, OLD, OUT = 20261207, OLD + [OUT, ROOT / "tick-labels-blind300-2.json"], ROOT / "tick-labels-blind300-3.json"


def main():
    harvest = Path(sys.argv[1])
    old = [o for f in OLD for o in json.loads(f.read_text())]
    held = {o["crop"][:36] for o in old}  # test sheets: the same 179 either round (blind300 adds no sheet)
    done = {o["crop"] for o in old}
    by_sheet, seen = {}, set()
    for f in sorted(harvest.glob("attempts*.csv")):
        for r in csv.DictReader(f.open()):
            c = r["crop"]
            if r["map_id"] in held and c and c not in done and c not in seen and (harvest / "crops" / c).exists():
                seen.add(c)
                by_sheet.setdefault(r["map_id"], []).append({"crop": c, "axis": r["axis"], "target": r["target"]})
    rng = random.Random(SEED)
    sheets = sorted(by_sheet)
    rng.shuffle(sheets)
    for s in sheets:
        by_sheet[s].sort(key=lambda o: o["crop"])
        rng.shuffle(by_sheet[s])
    pick = []
    for k in range(PER_SHEET):
        for s in sheets:
            if len(pick) < N and len(by_sheet[s]) > k:
                pick.append(by_sheet[s][k])
    rng.shuffle(pick)  # page order
    out = [{"i": i, **o, "label": None, "status": None} for i, o in enumerate(pick)]
    OUT.write_text(json.dumps(out, indent=1))
    print(f"pool {len(seen)} crops on {len(by_sheet)} sheets; drew {len(out)} on "
          f"{len({o['crop'][:36] for o in out})} sheets -> {OUT}")


if __name__ == "__main__":
    main()
