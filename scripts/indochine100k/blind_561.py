#!/usr/bin/env python3
"""Blind test of the published second-edition placement. Rule: docs/research/blind-test-561.md.
Run from the main checkout root:  python3 <wt>/scripts/indochine100k/blind_561.py draw
draw: the 30 sheets and the reserve order -> work/indochine-100k/blind-561/draw.json. Made once; downloads nothing."""
import glob, hashlib, json, random, sys
from pathlib import Path

HERE = Path(__file__).resolve()
W = HERE.parents[2] / "work/indochine-100k"
M = Path("work/indochine-100k")
OUT = W / "blind-561"
TRIAL = W / "grid-trial-561-hand.4f8a9adeaf0d.json"
SEED, N = 561, 30


def clicked():
    """Sheets that already hold a ground click in any points file."""
    seen = set()
    for f in glob.glob(str(W / "hand-points-561*.json")) + glob.glob(str(M / "*points*.json")):
        j = json.loads(Path(f).read_text())
        if isinstance(j, dict):
            seen |= {k for k, v in j.items() if isinstance(v, dict) and v.get("pairs")}
    return seen


def draw():
    out = OUT / "draw.json"
    if out.exists():
        sys.exit(f"{out} exists; the draw is made once")
    sha = hashlib.sha256(TRIAL.read_bytes()).hexdigest()[:12]
    assert sha == "4f8a9adeaf0d", sha
    sheets = {t["sheet"]: t["name"] for t in json.loads(TRIAL.read_text())["sheets"]}
    used = clicked()
    eligible = sorted(set(sheets) - used)
    assert (len(sheets), len(eligible)) == (348, 310), (len(sheets), len(eligible))
    order = random.Random(SEED).sample(eligible, len(eligible))
    OUT.mkdir(exist_ok=True)
    out.write_text(json.dumps({"seed": SEED, "trial_sha": sha, "eligible": len(eligible), "excluded_clicked": sorted(used & set(sheets)),
                               "sheets": [{"sheet": s, "name": sheets[s]} for s in order[:N]], "reserve": order[N:]}, indent=1))
    for i, s in enumerate(order[:N]):
        print(f"{i + 1:2d} {sheets[s]}")


if __name__ == "__main__":
    {"draw": draw}[sys.argv[1]]()
