#!/usr/bin/env python3
"""Draw the L7014 gate sample (rule: docs/research/l7014-gates.md). Run once, after the rule is committed.

    python3 scripts/l7014_gates/draw.py size     # HEAD 5 random PDFs (seed 20261216), estimate download size
    python3 scripts/l7014_gates/draw.py draw     # population, sample 50 + 10 reserve, hashes -> work/l7014-gates/draw.json

Downloads nothing but headers. No PDF is fetched here.
"""
import hashlib, json, random, sys, time, urllib.request
from pathlib import Path

OUT = Path("work/l7014-gates")
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
SEED_SAMPLE, SEED_HEAD = 20261212, 20261216
N, RESERVE = 50, 10


def population():
    cat = json.loads((OUT / "catalogue.json").read_text())["sheets"]
    pop = [x for x in cat if x["sheet"] and x["sheet"].startswith("L7014") and x["pdf"]]
    codes = [x["sheet"] for x in pop]
    assert len(codes) == len(set(codes)), "duplicate sheet code"
    return sorted(pop, key=lambda x: x["sheet"])


def head(url):
    time.sleep(1.0)
    r = urllib.request.urlopen(urllib.request.Request(url, method="HEAD", headers={"User-Agent": UA}), timeout=60)
    return int(r.headers.get("Content-Length", -1)), r.headers.get("Content-Type")


def size():
    pop = population()
    pick = random.Random(SEED_HEAD).sample(pop, 5)
    rows = []
    for x in pick:
        n, t = head(x["pdf"])
        rows.append({"sheet": x["sheet"], "bytes": n, "type": t})
        print(x["sheet"], n, t, flush=True)
    mean = sum(r["bytes"] for r in rows) / len(rows)
    print(f"mean {mean/1e6:.1f} MB; 50 sheets ~{50*mean/1e9:.2f} GB; 60 sheets ~{60*mean/1e9:.2f} GB; all {len(pop)} ~{len(pop)*mean/1e9:.1f} GB")
    (OUT / "head5.json").write_text(json.dumps({"rows": rows, "mean": mean}, indent=1))


def draw():
    pop = population()
    pick = random.Random(SEED_SAMPLE).sample(pop, N + RESERVE)
    rec = {"seed": SEED_SAMPLE, "population": len(pop),
           "population_codes_sha256": hashlib.sha256("\n".join(x["sheet"] for x in pop).encode()).hexdigest(),
           "catalogue_sha256": hashlib.sha256((OUT / "catalogue.json").read_bytes()).hexdigest(),
           "sample": [x["sheet"] for x in pick[:N]], "reserve": [x["sheet"] for x in pick[N:]]}
    (OUT / "draw.json").write_text(json.dumps(rec, indent=1))
    print(json.dumps({k: v for k, v in rec.items() if k not in ("sample", "reserve")}, indent=1))
    print("sample", rec["sample"]); print("reserve", rec["reserve"])


if __name__ == "__main__":
    {"size": size, "draw": draw}[sys.argv[1]]()
