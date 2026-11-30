"""Score the local tick reader on the hand labels, and run the false-accept test (negative set).

python3 false_accept.py <tick-harvest dir> [reads.json]

Every hand-labelled crop (four label files) is read once with tick_reader.read_all, cached in
reads.json. The audit gate accepts a crop when the full read is within 0.015 of the expected tick
value, or when the read is a whole grade equal to an expected whole-grade tick. We report
  - correct accepts: gate(read, expected = the printed label)
  - false accepts: gate(read, expected = a wrong value), where the wrong value is (a) a neighbour
    tick, label +-0.1 or +-0.2, or (b) any other label value on the same axis.
No-label crops must give no accept at all. Run with the work/ocr/.venv interpreter."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image

from tick_reader import read_all

TOL = 0.015
ROOT = Path(__file__).resolve().parents[2] / "work/indochine-100k"
FILES = [f"tick-labels-sample60{s}.json" for s in ("", "b", "c", "d")]


def one(args):
    path, axis = args
    return read_all(Image.open(path), axis)


def gate(r, expected):
    if r["full"] is not None and abs(r["full"] - expected) < TOL:
        return True
    return r["whole"] is not None and abs(expected - round(expected)) < 1e-6 and abs(r["whole"] - expected) < TOL


def main():
    crops = Path(sys.argv[1]) / "crops"
    cache = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("reads.json")
    lab = [o for f in FILES for o in json.loads((ROOT / f).read_text())
           if not o.get("note", "").startswith("label cut")]
    reads = json.loads(cache.read_text()) if cache.exists() else {}
    todo = [o for o in lab if o["crop"] not in reads]
    if todo:
        with ProcessPoolExecutor(6) as ex:
            for o, r in zip(todo, ex.map(one, [(crops / o["crop"], o["axis"]) for o in todo])):
                reads[o["crop"]] = r
        cache.write_text(json.dumps(reads))
    pool = {ax: sorted({round(o["label"], 1) for o in lab if o["axis"] == ax and o["label"] is not None})
            for ax in ("longitude", "latitude")}
    n = ok = wrong_read = empty = nb_crops = ot_crops = nolabel = nolabel_acc = 0
    for o in lab:
        r = reads[o["crop"]]
        any_read = r["full"] is not None or r["whole"] is not None
        if o["label"] is None:
            nolabel += 1
            nolabel_acc += any(gate(r, v) for v in pool[o["axis"]])
            continue
        n += 1
        if gate(r, o["label"]):
            ok += 1
            continue
        if not any_read:
            empty += 1
        else:
            wrong_read += 1
        nb = [round(o["label"] + d, 1) for d in (-0.2, -0.1, 0.1, 0.2)]
        nb_crops += any(gate(r, v) for v in nb)
        ot_crops += any(gate(r, v) for v in pool[o["axis"]] if abs(v - o["label"]) >= TOL)
    print(f"labelled crops {n}: accepted-correct {ok}, read-but-not-accepted {wrong_read}, empty {empty}")
    print(f"false-accept crops: neighbour tick {nb_crops}, any other axis value {ot_crops}")
    print(f"no-label crops {nolabel}: accepted against some value {nolabel_acc}")


if __name__ == "__main__":
    main()
