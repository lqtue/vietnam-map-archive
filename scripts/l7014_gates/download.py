#!/usr/bin/env python3
"""Download the sampled GeoPDFs (draw.json), one at a time, 1 request/second, browser User-Agent, no personal data.
Usage: download.py <sheet> [<sheet> ...]   (default: the 50 sampled). Files go to work/l7014-gates/pdf/ (git-ignored)."""
import json, sys, time, urllib.request
from pathlib import Path
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
W = Path("work/l7014-gates"); OUT = W / "pdf"; OUT.mkdir(parents=True, exist_ok=True)
cat = {x["sheet"]: x for x in json.loads((W / "catalogue.json").read_text())["sheets"]}
want = sys.argv[1:] or json.loads((W / "draw.json").read_text())["sample"]
for s in want:
    f = OUT / f"{s}.pdf"
    if f.exists() and f.stat().st_size > 100000:
        continue
    time.sleep(1.0)
    try:
        with urllib.request.urlopen(urllib.request.Request(cat[s]["pdf"], headers={"User-Agent": UA}), timeout=180) as r:
            f.write_bytes(r.read())
        print(s, f.stat().st_size, flush=True)
    except Exception as e:
        print(s, "ERROR", e, flush=True)
