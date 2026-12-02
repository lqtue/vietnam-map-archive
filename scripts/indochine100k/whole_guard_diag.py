"""Why does the guard refuse the whole-grade-only labels? For each such label not read with the flag on: is the LLR test
already failing with the guard forced open, or does the guard (cover / second line / ink) stop it?
work/ocr/.venv-train/bin/python whole_guard_diag.py   (main checkout; cached reads)"""
import collections, json, os
from pathlib import Path
import tick_whole_guard as wg
from whole_guard_report import SETS, LON_WHOLE, WORLD, G
TAU, GG = 3.0, -1.0
for name in SETS:
    labs = {o["crop"]: o for o in json.loads((WORLD / SETS[name]).read_text())}
    reads = json.loads((G / f"reads-{name}-v3g.json").read_text())
    on = json.loads((G / f"out-{name}-on.json").read_text())
    cnt = collections.Counter(); rows = []
    for c, o in labs.items():
        if c not in on or o["label"] is None:
            continue
        if not (o["i"] in LON_WHOLE if name == "lonv2" else o.get("note", "").startswith("whole grade only")):
            continue
        if on[c]["outcome"] == "correct":
            cnt["read"] += 1; continue
        e = reads[c]
        forced = wg.accept_guard(e, o["label"], TAU, GG, {"force": True})
        if not forced:
            cnt["LLR fails even with guard open"] += 1; rows.append((o["i"], "llr")); continue
        why = set()
        for ch, f in zip(e["chains"], e["guard"]):
            ok, cover, ib, ir, _ = wg.guard_ok(f, None, True)
            lim = wg.PARAMS["max_ink"] * f["h"] ** 2
            why.add(("cover" if not cover else "") + (" second" if f["second"] else "") + (" ink" if (ib > lim or ir > lim) else ""))
        cnt["guard stops it"] += 1; rows.append((o["i"], sorted(why)))
    print(name, dict(cnt)); print("  ", rows)
