#!/usr/bin/env python3
"""DEPARTURE from the rule: the 10-sheet reserve ran out (12 no-truth sheets in the sample + 3 in the reserve).
Extend the same seeded draw: random.Random(20261212).sample(sorted_population, 80); ranks 1-60 must equal draw.json;
ranks 61-80 are further reserve, used in order. Writes work/l7014-gates/draw-extra.json."""
import json, random, sys
sys.path.insert(0, "scripts/l7014_gates")
from draw import population, SEED_SAMPLE, OUT
pop = population()
codes = [x["sheet"] for x in random.Random(SEED_SAMPLE).sample(pop, 80)]
d = json.loads((OUT / "draw.json").read_text())
assert codes[:50] == d["sample"] and codes[50:60] == d["reserve"], "first 60 differ"
(OUT / "draw-extra.json").write_text(json.dumps({"extra_reserve": codes[60:]}, indent=1))
print(codes[60:])
