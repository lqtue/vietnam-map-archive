"""Score the local reader on the hand-labelled crops (four samples, 30 per axis each).

python3 score_sample.py <tick-harvest dir>   (crops in <dir>/crops)
Labels were read by eye before looking at any reader output; label null = no grade label in the
crop; a `note` starting "label cut" means the crop cut the label off, so it is skipped."""
import json
import sys
from pathlib import Path

from PIL import Image

from tick_reader import read_grade

d = Path(sys.argv[1])
root = Path(__file__).resolve().parents[2] / "work/indochine-100k"
lab = [o for f in ("tick-labels-sample60.json", "tick-labels-sample60b.json", "tick-labels-sample60c.json", "tick-labels-sample60d.json")
       for o in json.loads((root / f).read_text())]
ok = wrong = empty = none_ok = none_false = skipped = 0
for o in lab:
    if o.get("note", "").startswith("label cut"):
        skipped += 1
        continue
    v = read_grade(Image.open(d / "crops" / o["crop"]), o["axis"], expected=float(o["target"]))
    if o["label"] is None:
        none_false += v is not None
        none_ok += v is None
    elif v is None:
        empty += 1
    elif abs(v - o["label"]) < 1e-6:
        ok += 1
    else:
        wrong += 1
        print(f"wrong #{o['i']}: label {o['label']} read {v} expected {o['target']}")
print(f"labelled {ok + wrong + empty}: correct {ok}, wrong {wrong}, empty {empty}; "
      f"no-label crops {none_ok + none_false}: false reads {none_false}; cut-off skipped {skipped}")
