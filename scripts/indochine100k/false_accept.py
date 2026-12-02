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
FILES = ([os.environ["LABELS"]] if os.environ.get("LABELS")  # e.g. tick-labels-blind300.json (gate: tick-blind-gate.md)
         else [f"tick-labels-sample60{s}.json" for s in ("", "b", "c", "d")])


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
    if os.environ.get("READER") == "nnlex3":  # v3: v2 weights on the enhanced crop (tick_v3), scored like v2
        from tick_nn import load
        from tick_v3 import read_lex_v3
        if os.environ.get("NN_WHOLE_GUARD"):  # guarded whole form (tick_whole_guard.py): reads carry guard features
            from tick_whole_guard import read_lex_v3g as read_lex_v3
        net = load(os.environ["NN_WEIGHTS"])
        return [read_lex_v3(Image.open(crops / o["crop"]), o["axis"], net) for o in todo]
    if os.environ.get("READER") == "nn":
        from tick_nn import load, read_all_nn
        net = load(os.environ["NN_WEIGHTS"])
        return [read_all_nn(Image.open(crops / o["crop"]), o["axis"], net) for o in todo]
    with ProcessPoolExecutor(6) as ex:
        return list(ex.map(one, [(crops / o["crop"], o["axis"]) for o in todo]))


def accepts(rs, expected):
    return all(gate(r, expected) for r in rs)


WIN = float(os.environ["NN_WIN"]) if os.environ.get("NN_WIN") else None  # window rule (tick-edge-window.md)


def acc(o, rs, v):
    """accepts() plus the window rule: with NN_WIN set, a value further than NN_WIN from the crop's catalogue-expected
    tick (o["target"]) is never accepted. Crops without a target are unaffected."""
    if WIN is not None and "target" in o and abs(v - float(o["target"])) > WIN + 1e-9:
        return False
    return accepts(rs, v)


def gate(r, expected):
    if r.get("v2"):  # v2 entry (NN_TAU = LLR threshold, NN_G = guard)
        from tick_score_v2 import accept_v2
        if os.environ.get("NN_WHOLE_GUARD"):  # needs NN_NOWHOLE=1 too; raises on a read without guard features
            from tick_whole_guard import accept_guard
            assert os.environ.get("NN_NOWHOLE"), "NN_WHOLE_GUARD=1 builds on NN_NOWHOLE=1"
            return accept_guard(r, expected, float(os.environ["NN_TAU"]), float(os.environ["NN_G"]))
        return accept_v2(r, expected, float(os.environ["NN_TAU"]), float(os.environ["NN_G"]),
                         whole=not os.environ.get("NN_NOWHOLE"))  # NN_NOWHOLE=1: v2w, no whole-grade form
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
           if not o.get("note", "").startswith(("label cut", "unreadable"))
           and o.get("status", "set") is not None]  # blind file: unanswered crops have status None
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
    off_target = off_target_acc = fa_union = 0  # the pipeline's own case: label != the tick it expects, yet accepted
    out = {}  # per crop: outcome and the wrong values accepted (DUMP=<path> writes it; paired_blind.py reads it)
    for o in lab:
        r = reads[o["crop"]]
        rs = [r] + [x[o["crop"]] for x in others]
        any_read = bool(r["chains"]) if "chains" in r else (r["full"] is not None or r["whole"] is not None)
        if o["label"] is None:
            nolabel += 1
            hit = [v for v in pool[o["axis"]] if acc(o, rs, v)]
            nolabel_acc += bool(hit)
            out[o["crop"]] = {"i": o.get("i"), "outcome": "false accept" if hit else "no label, none accepted", "accepted": hit}
            continue
        n += 1
        bad_target = False
        if "target" in o and abs(o["label"] - float(o["target"])) >= TOL:
            off_target += 1
            bad_target = acc(o, rs, float(o["target"]))
            off_target_acc += bad_target
        if acc(o, rs, o["label"]):
            ok += 1
            fa_union += bad_target
            out[o["crop"]] = {"i": o.get("i"), "outcome": "false accept" if bad_target else "correct",
                              "accepted": [float(o["target"])] if bad_target else []}
            continue
        if not any_read:
            empty += 1
        else:
            wrong_read += 1
        nb = [round(o["label"] + d, 1) for d in (-0.2, -0.1, 0.1, 0.2)]
        nb_hit = any(acc(o, rs, v) for v in nb)
        ot_hit = any(acc(o, rs, v) for v in pool[o["axis"]] if abs(v - o["label"]) >= TOL)
        nb_crops += nb_hit
        ot_crops += ot_hit
        fa_union += nb_hit or ot_hit or bad_target
        wrong = sorted({v for v in nb + pool[o["axis"]] + ([float(o["target"])] if bad_target else [])
                        if abs(v - o["label"]) >= TOL and acc(o, rs, v)})
        out[o["crop"]] = {"i": o.get("i"), "outcome": "false accept" if (nb_hit or ot_hit or bad_target) else "missed",
                          "accepted": wrong}
    print(f"labelled crops {n}: accepted-correct {ok}, read-but-not-accepted {wrong_read}, empty {empty}")
    print(f"false-accept crops: neighbour tick {nb_crops}, any other axis value {ot_crops}")
    print(f"no-label crops {nolabel}: accepted against some value {nolabel_acc}")
    print(f"label differs from the expected tick on {off_target} crops: expected tick accepted on {off_target_acc}")
    print(f"gate: false-accept crops {fa_union + nolabel_acc} of {n + nolabel} (labelled + no-label); "
          f"correct {ok} of {n}")
    for c, e in out.items():
        if e["outcome"] == "false accept":
            print(f"  false accept: #{e['i']} {c} label {next(o['label'] for o in lab if o['crop'] == c)} accepted {e['accepted']}")
    if os.environ.get("DUMP"):
        Path(os.environ["DUMP"]).write_text(json.dumps(out, indent=0))


if __name__ == "__main__":
    main()
