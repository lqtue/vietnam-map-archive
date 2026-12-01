"""Attack test: force the guard to pass (force=True) and list every false accept the whole form then brings, with each
crop's ink counts, so the guard's margin is visible. Validation set, gate 1, gate 2 (cached reads, no net).
work/ocr/.venv-train/bin/python whole_guard_attack.py   (from the main checkout)"""
import contextlib, io, json, os
from pathlib import Path
import tick_whole_guard as wg
from tick_nn import lexicon
from whole_guard_tune import val_fa, G, WORLD, ROOT, WIN, TAU, GG

os.environ.update({"NN_TAU": "3", "NN_G": "-1", "NN_NOWHOLE": "1", "NN_WIN": "1.0", "NN_WHOLE_GUARD": "1", "READER": "nnlex3"})
rows = json.loads((G / "reads-val-v3g.json").read_text())
F = {"force": True}
for r in rows:
    ints = [v for v in {x[0] for x in lexicon(r["axis"])} if abs(v - round(v)) < 1e-6 and 0.05 < abs(v - r["target"]) <= WIN + 1e-9]
    for kind, e, vs in (("label", r["read"], ints), ("masked", r["masked"], ints + ([r["target"]] if abs(r["target"] - round(r["target"])) < 1e-6 else []))):
        if e is None:
            continue
        bad = [v for v in vs if wg.accept_guard(e, v, TAU, GG, F)]
        if bad:
            fs = e["guard"]
            print(f"val {kind} {Path(r['crop']).name} accepts {bad}; ink below/right (thr140, default region): " +
                  "; ".join(f"{wg.guard_ok(f, wg.PARAMS, True)[2:4]} cover={wg.guard_ok(f, wg.PARAMS, True)[1]}" for f in fs))
import importlib, false_accept
sets = {"g1": ("tick-labels-blind300-adjudicated.json", G / "reads-g1-v3g.json"), "g2": ("tick-labels-blind300-2-checked.json", G / "reads-g2-v3g.json")}
for name, (lab, cache) in sets.items():
    os.environ["LABELS"] = lab
    import sys; sys.argv = ["x", str(ROOT / "tick-harvest-all"), str(cache)]
    importlib.reload(false_accept)
    d = G / f"attack-{name}.json"; os.environ["DUMP"] = str(d)
    wg.PARAMS.update(F)
    with contextlib.redirect_stdout(io.StringIO()) as b:
        false_accept.main()
    print(name, "forced guard:", b.getvalue().strip().splitlines()[-1] if False else "")
    out = json.loads(d.read_text()); reads = json.loads(cache.read_text())
    wg.PARAMS.pop("force")
    for c, e in out.items():
        if e["outcome"] == "false accept":
            fs = reads[c]["guard"]
            print(f"  {name} #{e['i']} {c} accepts {e['accepted']}; " + "; ".join(f"ink(below,right)={wg.guard_ok(f, wg.PARAMS, True)[2:4]} cover={wg.guard_ok(f, wg.PARAMS, True)[1]} second={f['second']} ok={wg.guard_ok(f)}" for f in fs))
