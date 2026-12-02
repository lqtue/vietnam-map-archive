"""Exploratory: how many series-325 sheets would be placed from the reads we hold? (2026-12-02, not a gate)

python3 <this> <work/indochine-100k dir> [set dir name, default tick-325-sheet]   reads <set>/{draw.json,stack-reads.json} (tick_stack_join.py output)
Gate C's 300 crops are not in the set (144 of them sit in the training-half folder; left out by name).

Axis rule (per sheet, per axis):
- a crop "confirms" its tick when the reader accepts exactly the expected value;
- the axis counts when >= 2 different ticks are confirmed and NO crop on that axis accepts any other value
  (geometry check: ticks on a sheet share one offset; a misread or a shifted catalogue box breaks it, so the axis is refused).
A sheet is placed when both axes count.

Two readers, from the same run:
- cand: the stack-join candidate as frozen for gate C (refuse on conflict, box-only values need margin 4.0);
- gateB: full crop + detector boxes, no joins, no bare-grade rule (the gate-B reader, approximated from the same run).
Checks against labels we hold (gate A and gate B checked labels): every confirmed crop's printed label, and the catalogue
fault sheets 84, 85, 88, 159 (their placement is wrong, so a placed fault sheet is a wrong placement)."""
import json, sys
from collections import defaultdict
from pathlib import Path

W = Path(sys.argv[1]); SET = sys.argv[2] if len(sys.argv) > 2 else "tick-325-sheet"; WT = Path(__file__).resolve().parents[2] / "work/indochine-100k"
draw = json.loads((W / f"{SET}/draw.json").read_text())
r = json.loads((W / f"{SET}/stack-reads.json").read_text())
fault = set(json.loads((WT / "tick-325-split.json").read_text())["excluded"])
labels = {}  # a label counts only for the image it was typed on: same file name exists in several folders with different boxes
for f, src in (("tick-labels-325-blind300-checked.json", "tick-325-blind"), ("tick-labels-325-lon-v2-claude.json", "tick-325-lon-v2"),
               ("tick-labels-325b-checked.json", "tick-325b")):
    for o in json.loads((WT / f).read_text()):
        if o.get("status") in ("label", "none"):
            labels[(src, o["crop"])] = o.get("label")
TB = 4.0


def cand(e):
    a = e["accepted"] if len(set(e["accepted"])) <= 1 else []
    full = {round(v, 2) for v in e["full"]}
    return {round(v, 2) for v in a if round(v, 2) in full or e["score_box"].get(str(v), -1e9) >= TB}


def gateb(e, t):
    a = {round(v, 2) for v in e["full"] + e["single"]}
    if e["bare_used"]:
        a.discard(round(t, 2))  # may also drop a full-form read of a whole grade: conservative
    return a


for name, fn in (("cand", lambda e, t: cand(e)), ("gateB", gateb)):
    ax = defaultdict(lambda: {"ok": set(), "bad": 0, "n": 0})
    crops_read = crops_n = lab_wrong = lab_checked = 0; wrong = []
    for o in draw:
        e = r.get(o["crop"])
        if e is None:
            continue
        t = round(float(o["target"]), 2); a = fn(e, t); k = (o["sheet"], o["axis"])
        ax[k]["n"] += 1; crops_n += 1
        if a == {t}:
            ax[k]["ok"].add(t); crops_read += 1
            lk = (o["src"], o["crop"])
            if lk in labels:
                lab_checked += 1; bad = labels[lk] is None or abs(labels[lk] - t) > 1e-6; lab_wrong += bad
                if bad: wrong.append((o["src"], o["crop"][-28:], labels[lk]))
        elif a:
            ax[k]["bad"] += 1
    sheets = {s for s, _ in ax}
    good = lambda s, a_: len(ax[(s, a_)]["ok"]) >= 2 and ax[(s, a_)]["bad"] == 0
    placed = {s for s in sheets if good(s, "latitude") and good(s, "longitude")}
    shifted = {s for s, _ in ax if ax[(s, _)]["bad"]}
    possible = {s for s in sheets if ax[(s, "latitude")]["n"] >= 2 and ax[(s, "longitude")]["n"] >= 2}
    print(f"{name}: crops read as expected {crops_read}/{crops_n}; sheets placed {len(placed)}/{len(sheets)} "
          f"({len(placed & possible)} of {len(possible)} sheets that hold >= 2 crops per axis); "
          f"axes refused for an off-target accept: {len(shifted)} sheets; fault sheets placed: {len(placed & fault)} of {len(fault & sheets)}; "
          f"confirmed crops with a label: {lab_checked}, wrong: {lab_wrong}")
    print("   wrong:", wrong)
    json.dump(sorted(placed), open(W / f"{SET}/placed-{name}.json", "w"))
    json.dump({f"{s}|{a_}": {"ok": sorted(v["ok"]), "bad": v["bad"], "n": v["n"]} for (s, a_), v in ax.items()}, open(W / f"{SET}/axis-{name}.json", "w"))
