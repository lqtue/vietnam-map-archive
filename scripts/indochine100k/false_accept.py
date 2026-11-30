"""False-accept test for the local tick reader (the 'negative set').

python3 false_accept.py <tick-harvest dir> [reads.json]

Every hand-labelled crop (four label files) is read once. The audit accepts a read when it is within
0.015 of the expected tick value. A confident wrong value needs the right numeral read beside the
WRONG expected value, so for each crop we ask: would the reader's output be accepted if the expected
value were (a) a neighbour tick, label +-0.1 or +-0.2, or (b) any other value of the same axis seen in
the labels (a different tick or sheet)? Reads are cached in reads.json (default beside this script's
scratch dir argument) so the report reruns in seconds. Run with the work/ocr/.venv interpreter."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image

from tick_reader import read_grade

TOL = 0.015
ROOT = Path(__file__).resolve().parents[2] / "work/indochine-100k"
FILES = [f"tick-labels-sample60{s}.json" for s in ("", "b", "c", "d")]


def one(args):
    path, axis = args
    im = Image.open(path)
    return read_grade(im, axis, True), read_grade(im, axis, False)


def main():
    crops = Path(sys.argv[1]) / "crops"
    cache = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("reads.json")
    lab = [o for f in FILES for o in json.loads((ROOT / f).read_text())
           if not o.get("note", "").startswith("label cut")]
    reads = json.loads(cache.read_text()) if cache.exists() else {}
    todo = [o for o in lab if o["crop"] not in reads]
    if todo:
        with ProcessPoolExecutor(4) as ex:
            for o, r in zip(todo, ex.map(one, [(crops / o["crop"], o["axis"]) for o in todo])):
                reads[o["crop"]] = r
        cache.write_text(json.dumps(reads))
    pool = {ax: sorted({round(o["label"], 1) for o in lab if o["axis"] == ax and o["label"] is not None})
            for ax in ("longitude", "latitude")}
    for name, k in (("with whole-grade fallback", 0), ("full reads only", 1)):
        n = right = acc_any = nb_pairs = nb_fa = nb_crops = ot_pairs = ot_fa = ot_crops = 0
        for o in lab:
            if o["label"] is None:
                continue
            n += 1
            r = reads[o["crop"]][k]
            if r is None:
                continue
            right += abs(r - o["label"]) < TOL
            nbs = [round(o["label"] + d, 1) for d in (-0.2, -0.1, 0.1, 0.2)]
            hit = [v for v in nbs if abs(r - v) < TOL]
            nb_pairs += len(nbs)
            nb_fa += len(hit)
            nb_crops += bool(hit)
            others = [v for v in pool[o["axis"]] if abs(v - o["label"]) >= TOL]
            hit2 = [v for v in others if abs(r - v) < TOL]
            ot_pairs += len(others)
            ot_fa += len(hit2)
            ot_crops += bool(hit2)
        print(f"[{name}] labelled crops {n}: accepted-correct {right}")
        print(f"  neighbour tick (+-0.1, +-0.2): false accepts {nb_fa} of {nb_pairs} pairs; crops with a false accept {nb_crops} of {n}")
        print(f"  any other value on the axis:   false accepts {ot_fa} of {ot_pairs} pairs; crops with a false accept {ot_crops} of {n}")


if __name__ == "__main__":
    main()
