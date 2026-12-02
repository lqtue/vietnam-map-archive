"""Choose the whole-grade guard parameters on the validation set and gates 1-2 only (never gate 3, never series 325).

work/ocr/.venv-train/bin/python whole_guard_tune.py <out.json>     (from the main checkout; cached reads only, no net)

Selection rule, written before the run (see docs/research/tick-whole-guard.md):
  1. Keep grid points with 0 false accepts on the validation set (every integer within 1.0 grade of the target, on the
     label crops and on the label-erased crops) AND 0 false accepts on gates 1 and 2 under the full scorer.
  2. Among them take the most whole-grade-only labels read correctly on gates 1 + 2 (note 'whole grade only');
     ties: the smaller max_ink, then the smaller bot, then the smaller right.
Stage-wise numbers for every point are written to <out.json>."""
import contextlib
import io
import itertools
import json
import os
import sys
from pathlib import Path

import tick_whole_guard as wg
from tick_nn import lexicon

ROOT = Path("work/indochine-100k")
G = ROOT / "whole-guard"
WORLD = Path(__file__).resolve().parents[2] / "work/indochine-100k"
TAU, GG, WIN = 3.0, -1.0, 1.0
GRID = {"top": wg.TOPS, "bot": wg.BOTS, "side": wg.SIDES, "right": wg.RIGHTS, "thr": wg.THRS,
        "max_ink": (0.0, 0.01, 0.03, 0.1)}


def val_fa(rows, p):
    fa_l = fa_m = 0
    for r in rows:
        ints = [v for v in {x[0] for x in lexicon(r["axis"])} if abs(v - round(v)) < 1e-6
                and abs(v - r["target"]) <= WIN + 1e-9 and abs(v - r["target"]) > 0.05]
        fa_l += any(wg.accept_guard(r["read"], v, TAU, GG, p) for v in ints)
        if r["masked"] is not None:
            ints_m = ints + ([r["target"]] if abs(r["target"] - round(r["target"])) < 1e-6 else [])
            fa_m += any(wg.accept_guard(r["masked"], v, TAU, GG, p) for v in ints_m)
    return fa_l, fa_m


def gate(labels, reads, crops, p, dump):
    import false_accept as fa
    os.environ["DUMP"] = str(dump)
    wg.PARAMS.update(p)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        fa.main()
    return buf.getvalue()


def main():
    os.environ.update({"NN_TAU": "3", "NN_G": "-1", "NN_NOWHOLE": "1", "NN_WIN": "1.0", "NN_WHOLE_GUARD": "1",
                       "READER": "nnlex3"})
    rows = json.loads((G / "reads-val-v3g.json").read_text())
    res = []
    for vals in itertools.product(*GRID.values()):
        p = dict(zip(GRID, vals))
        res.append({"p": p, "val_fa_label": None})
    # validation first (cheap); gates only for validation-clean points
    clean = []
    for r in res:
        r["val_fa_label"], r["val_fa_masked"] = val_fa(rows, r["p"])
        if r["val_fa_label"] + r["val_fa_masked"] == 0:
            clean.append(r)
    print(len(res), "grid points;", len(clean), "clean on validation", flush=True)
    sets = {"g1": ("tick-labels-blind300-adjudicated.json", G / "reads-g1-v3g.json"),
            "g2": ("tick-labels-blind300-2-checked.json", G / "reads-g2-v3g.json")}
    for r in clean:
        for name, (lab, cache) in sets.items():
            os.environ["LABELS"] = lab
            sys.argv = ["false_accept.py", str(ROOT / "tick-harvest-all"), str(cache)]
            import importlib, false_accept
            importlib.reload(false_accept)  # FILES read from env at import
            d = G / f"tune-{name}.json"
            os.environ["DUMP"] = str(d)
            wg.PARAMS.update(r["p"])
            with contextlib.redirect_stdout(io.StringIO()):
                false_accept.main()
            out = json.loads(d.read_text())
            labs = {o["crop"]: o for o in json.loads((WORLD / lab).read_text())}
            whole = [c for c, o in labs.items() if o.get("note", "").startswith("whole grade only") and c in out]
            r[name] = {"fa": [c for c, e in out.items() if e["outcome"] == "false accept"],
                       "correct": sum(e["outcome"] == "correct" for e in out.values()),
                       "whole_only_correct": sum(out[c]["outcome"] == "correct" for c in whole), "whole_only": len(whole)}
    ok = [r for r in clean if not r["g1"]["fa"] and not r["g2"]["fa"]]
    key = lambda r: (-(r["g1"]["whole_only_correct"] + r["g2"]["whole_only_correct"]), r["p"]["max_ink"], r["p"]["bot"], r["p"]["right"])
    pick = min(ok, key=key) if ok else None
    Path(sys.argv_out).write_text(json.dumps({"grid": res, "picked": pick}, indent=1))
    print("picked:", pick)


if __name__ == "__main__":
    sys.argv_out = sys.argv[1]
    main()
