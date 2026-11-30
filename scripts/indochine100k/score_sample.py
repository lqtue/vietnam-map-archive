"""Score the local reader on the 60 hand-labelled crops (seed 20261201, 30 per axis).

python3 score_sample.py <tick-harvest dir>   (crops in <dir>/crops)
Labels were read by eye before looking at any reader output; null = no grade label in the crop."""
import json
import sys
from pathlib import Path

from PIL import Image

from tick_reader import read_grade

d = Path(sys.argv[1])
lab = json.loads((Path(__file__).resolve().parents[2] / "work/indochine-100k/tick-labels-sample60.json").read_text())
ok = wrong = empty = none_ok = none_false = 0
for o in lab:
    v = read_grade(Image.open(d / "crops" / o["crop"]), o["axis"])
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
      f"no-label crops {none_ok + none_false}: false reads {none_false}")
