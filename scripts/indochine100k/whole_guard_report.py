"""Tables for tick-whole-guard.md from the DUMPs of whole_guard_final.sh (no net). Run from the main checkout:
work/ocr/.venv-train/bin/python whole_guard_report.py"""
import json
from pathlib import Path
from scipy.stats import beta

WORLD = Path("/Users/airm1/Work/Projects/vma-indochine/work/indochine-100k")
G = Path("work/indochine-100k/whole-guard")
SETS = {"g1": "tick-labels-blind300-adjudicated.json", "g2": "tick-labels-blind300-2-checked.json",
        "g3": "tick-labels-blind300-3-checked.json", "s325": "tick-labels-325-stage1-checked.json",
        "lonv2": "tick-labels-325-lon-v2-claude.json"}
LON_WHOLE = {28, 51, 90, 153, 179, 201, 219, 224, 226, 246, 259, 267, 281}  # tick-blind-gate-325.md, Coverage ceiling
OLD = {"g1": "tick-blind", "g2": "tick-blind-2", "g3": "tick-blind-3", "s325": "tick-325-blind", "lonv2": "tick-325-lon-v2"}


def cp(k, n):
    return beta.ppf(0.95, k + 1, n - k)


def stats(name, axis=None):
    labs = {o["crop"]: o for o in json.loads((WORLD / SETS[name]).read_text())}
    res = {}
    for mode in ("off-old", "off-new", "on"):
        out = json.loads((G / f"out-{name}-{mode}.json").read_text())
        use = {c: e for c, e in out.items() if axis is None or labs[c]["axis"] == axis}
        lab = [c for c in use if labs[c]["label"] is not None]
        whole = [c for c in lab if (labs[c]["i"] in LON_WHOLE if name == "lonv2" else labs[c].get("note", "").startswith("whole grade only"))]
        res[mode] = {"n": len(use), "labelled": len(lab), "correct": sum(use[c]["outcome"] == "correct" for c in lab),
                     "fa": sorted((labs[c]["i"], use[c]["accepted"]) for c, e in use.items() if e["outcome"] == "false accept"),
                     "whole_only": len(whole), "whole_correct": sum(use[c]["outcome"] == "correct" for c in whole),
                     "whole_fixed": sorted(labs[c]["i"] for c in whole if use[c]["outcome"] == "correct" and out[c]["outcome"] == "correct"
                                           and json.loads((G / f"out-{name}-off-old.json").read_text())[c]["outcome"] != "correct"),
                     "outcomes": {c: e["outcome"] for c, e in use.items()}}
    return res


def identity(name):
    a = json.loads((G / f"out-{name}-off-old.json").read_text()); b = json.loads((G / f"out-{name}-off-new.json").read_text())
    old = json.loads((WORLD.parent.parent.parent / "vietnam-map-archive/work/indochine-100k" / OLD[name] / "reads-v3.json").read_text())
    new = json.loads((G / f"reads-{name}-v3g.json").read_text())
    lp_same = all(old[c]["chains"] == new[c]["chains"] for c in old if c in new)
    return a == b, lp_same, len(old), len(new)


if __name__ == "__main__":
    for name in SETS:
        r = stats(name)
        ident = identity(name)
        print(f"## {name}: flag-off old cache vs new cache dumps identical={ident[0]}, chains identical={ident[1]} ({ident[2]} old, {ident[3]} new)")
        for mode in ("off-old", "on"):
            x = r[mode]
            print(f"  {mode}: scored {x['n']}, labelled {x['labelled']}, correct {x['correct']}, false-accept crops {len(x['fa'])} {x['fa']}, "
                  f"bound(95%) {cp(len(x['fa']), x['n']):.4f}, whole-only correct {x['whole_correct']}/{x['whole_only']}")
        print("  new whole-grade-only reads (crop #):", r["on"]["whole_fixed"])
        gained = [c for c in r["on"]["outcomes"] if r["on"]["outcomes"][c] == "correct" and r["off-old"]["outcomes"][c] != "correct"]
        lost = [c for c in r["on"]["outcomes"] if r["on"]["outcomes"][c] != "correct" and r["off-old"]["outcomes"][c] == "correct"]
        print(f"  correct gained {len(gained)}, lost {len(lost)} {lost}")
    # series 325 combined: stage-1 latitude + lon-v2 longitude
    a, b = stats("s325", "latitude"), stats("lonv2")
    for mode in ("off-old", "on"):
        lab = a[mode]["labelled"] + b[mode]["labelled"]; cor = a[mode]["correct"] + b[mode]["correct"]
        wo = a[mode]["whole_only"] + b[mode]["whole_only"]; wc = a[mode]["whole_correct"] + b[mode]["whole_correct"]
        print(f"## series 325 combined {mode}: correct {cor}/{lab} = {cor/lab:.3f} (bar 0.85), whole-only {wc}/{wo}, "
              f"fa {len(a[mode]['fa'])}+{len(b[mode]['fa'])}")

    # gates 1-3, by what the crop prints (whole-bare-recount.tsv, made by eye; the page's note counts any typed bare grade)
    import csv
    rows = list(csv.DictReader((WORLD / "whole-bare-recount.tsv").open(), delimiter="\t"))
    for g in ("g1", "g2", "g3"):
        labs = {o["i"]: o for o in json.loads((WORLD / SETS[g]).read_text())}
        off = json.loads((G / f"out-{g}-off-old.json").read_text()); on = json.loads((G / f"out-{g}-on.json").read_text())
        for kind in ("bare grade", "grade,00 minutes"):
            ids = [int(r["crop_i"]) for r in rows if r["set"] == g and r["printed_by_eye"] == kind]
            a = [i for i in ids if off[labs[i]["crop"]]["outcome"] == "correct"]
            b = [i for i in ids if on[labs[i]["crop"]]["outcome"] == "correct"]
            print(f"## {g} noted-whole labels that print a {kind}: {len(ids)}; read off {len(a)}, on {len(b)}; new {sorted(set(b) - set(a))}")
