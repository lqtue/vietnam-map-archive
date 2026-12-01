"""Score the local tick reader on the hand labels, and run the false-accept test (negative set).

python3 false_accept.py <tick-harvest dir> <reads.json> [<more reads.json> ...]

READER=nnlex scores every legal label with the CTC forward pass (tick_nn.read_lex) and accepts the
expected tick when P(expected | crop) >= NN_TAU and log p(expected) >= NN_FLOOR (both set on
validation sheets by calibrate_nn.py, never here).
With READER=nn and NN_WEIGHTS=<weights.pt> (work/ocr/.venv-train interpreter) the crops are read by
tick_nn instead of Tesseract. Give several caches to score them together: a crop is accepted only
when every reader passes (the second reader is a veto; the pair counts as one reader).

Every hand-labelled crop (four label files) is read once with tick_reader.read_all, cached in
reads.json. The audit gate accepts a crop when the full read is within 0.015 of the expected tick
value, or when the read is a whole grade equal to an expected whole-grade tick. We report
  - correct accepts: gate(read, expected = the printed label)
  - false accepts: gate(read, expected = a wrong value), where the wrong value is (a) a neighbour
    tick, label +-0.1 or +-0.2, or (b) any other label value on the same axis.
No-label crops must give no accept at all. Run with the work/ocr/.venv interpreter."""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image

TOL = 0.015
ROOT = Path(__file__).resolve().parents[2] / "work/indochine-100k"
FILES = [f"tick-labels-sample60{s}.json" for s in ("", "b", "c", "d")]


def one(args):
    from tick_reader import read_all  # Tesseract; the training venv has no pytesseract
    path, axis = args
    return read_all(Image.open(path), axis)


def compute(todo, crops):
    if os.environ.get("READER") == "nnlex":
        from tick_nn import load, read_lex
        net = load(os.environ["NN_WEIGHTS"])
        return [read_lex(Image.open(crops / o["crop"]), o["axis"], net) for o in todo]
    if os.environ.get("READER") == "nnlex2":  # v2: candidates_v2 chains, LLR + free-path guard (tick_score_v2)
        from tick_nn import load
        from tick_score_v2 import read_lex_v2
        net = load(os.environ["NN_WEIGHTS"])
        return [read_lex_v2(Image.open(crops / o["crop"]), o["axis"], net) for o in todo]
    if os.environ.get("READER") == "nnlex21":  # v2.1: candidates_v21 (chains extended to the outer glyphs)
        from tick_nn import load
        from tick_score_v2 import read_lex_v21
        net = load(os.environ["NN_WEIGHTS"])
        return [read_lex_v21(Image.open(crops / o["crop"]), o["axis"], net) for o in todo]
    if os.environ.get("READER") == "nn":
        from tick_nn import load, read_all_nn
        net = load(os.environ["NN_WEIGHTS"])
        return [read_all_nn(Image.open(crops / o["crop"]), o["axis"], net) for o in todo]
    with ProcessPoolExecutor(6) as ex:
        return list(ex.map(one, [(crops / o["crop"], o["axis"]) for o in todo]))


def accepts(rs, expected):
    return all(gate(r, expected) for r in rs)


def gate(r, expected):
    if r.get("v2"):  # v2 entry (NN_TAU = LLR threshold, NN_G = guard)
        from tick_score_v2 import accept_v2
        return accept_v2(r, expected, float(os.environ["NN_TAU"]), float(os.environ["NN_G"]))
    if "chains" in r:  # tick_nn.read_lex entry: P(expected | crop) among all legal labels, plus a floor
        from tick_nn import posterior
        post, logp = posterior(r, expected)
        return post >= float(os.environ["NN_TAU"]) and logp >= float(os.environ["NN_FLOOR"])
    if r["full"] is not None and abs(r["full"] - expected) < TOL:
        return True
    return r["whole"] is not None and abs(expected - round(expected)) < 1e-6 and abs(r["whole"] - expected) < TOL


def main():
    crops = Path(sys.argv[1]) / "crops"
    caches = [Path(a) for a in sys.argv[2:]] or [Path("reads.json")]
    cache = caches[0]
    lab = [o for f in FILES for o in json.loads((ROOT / f).read_text())
           if not o.get("note", "").startswith("label cut")]
    reads = json.loads(cache.read_text()) if cache.exists() else {}
    todo = [o for o in lab if o["crop"] not in reads]
    if todo:
        for o, r in zip(todo, compute(todo, crops)):
            reads[o["crop"]] = r
        cache.write_text(json.dumps(reads))
    others = [json.loads(c.read_text()) for c in caches[1:]]
    pool = {ax: sorted({round(o["label"], 1) for o in lab if o["axis"] == ax and o["label"] is not None})
            for ax in ("longitude", "latitude")}
    n = ok = wrong_read = empty = nb_crops = ot_crops = nolabel = nolabel_acc = 0
    for o in lab:
        r = reads[o["crop"]]
        rs = [r] + [x[o["crop"]] for x in others]
        any_read = bool(r["chains"]) if "chains" in r else (r["full"] is not None or r["whole"] is not None)
        if o["label"] is None:
            nolabel += 1
            nolabel_acc += any(accepts(rs, v) for v in pool[o["axis"]])
            continue
        n += 1
        if accepts(rs, o["label"]):
            ok += 1
            continue
        if not any_read:
            empty += 1
        else:
            wrong_read += 1
        nb = [round(o["label"] + d, 1) for d in (-0.2, -0.1, 0.1, 0.2)]
        nb_crops += any(accepts(rs, v) for v in nb)
        ot_crops += any(accepts(rs, v) for v in pool[o["axis"]] if abs(v - o["label"]) >= TOL)
    print(f"labelled crops {n}: accepted-correct {ok}, read-but-not-accepted {wrong_read}, empty {empty}")
    print(f"false-accept crops: neighbour tick {nb_crops}, any other axis value {ot_crops}")
    print(f"no-label crops {nolabel}: accepted against some value {nolabel_acc}")


if __name__ == "__main__":
    main()
