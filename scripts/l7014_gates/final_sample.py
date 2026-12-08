#!/usr/bin/env python3
"""Apply the rule's replacement: drop no-truth sheets from the sample, replace each by the next passing sheet in the
reserve list (then, DEPARTURE, in draw-extra.json). Writes work/l7014-gates/final.json. Run after truth.py on all."""
import json
from pathlib import Path
W = Path("work/l7014-gates")
d = json.loads((W / "draw.json").read_text()); ex = json.loads((W / "draw-extra.json").read_text())["extra_reserve"]
t = json.loads((W / "truth.json").read_text())
ok = lambda s: s in t and not t[s]["why"]
keep = [s for s in d["sample"] if ok(s)]
dropped = [s for s in d["sample"] if not ok(s)]
pool = [s for s in d["reserve"] + ex if s in t]   # only reserves already read for truth, in order
used, skipped = [], []
for s in pool:
    if len(keep) + len(used) >= 50: break
    (used if ok(s) else skipped).append(s)
final = keep + used
assert len(final) == 50, len(final)
json.dump({"final": final, "dropped": dropped, "replacements": used, "reserve_failed_truth": skipped,
           "from_original_reserve": [s for s in used if s in d["reserve"]], "from_extra_reserve": [s for s in used if s in ex]},
          open(W / "final.json", "w"), indent=1)
print(len(dropped), "dropped;", len(used), "replacements;", len(skipped), "reserve sheets failed truth")
