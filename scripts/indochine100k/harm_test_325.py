#!/usr/bin/env python3
"""1st edition: blind harm test of the automatic placement (rule: docs/research/harm-test-325.md). The page, click store
and repeats are blind_561's. Local only; pictures are third-party scans and stay out of the repository.
    python3 harm_test_325.py draw                         # once
    VMA_TILES_R2=1 python3 harm_test_325.py fetch   # half-size pictures, tiles host only
    python3 harm_test_325.py serve                        # http://127.0.0.1:8823
    python3 harm_test_325.py score                        # once, after the sitting"""
import hashlib, json, random, sys
from pathlib import Path
HERE = Path(__file__).resolve(); sys.path.insert(0, str(HERE.parent))
import blind_harm_325 as B
REPO = HERE.parents[2]; ROOT = REPO / "work/indochine-100k"; W = ROOT / "harm-test-325"
RUN = REPO / "work/placement/runs/indochine-100k/2026-12-13-stage-1st-v11/routing.json"
SEED, N, PORT = "325:harm-test", 30, 8823
L = json.loads((ROOT / "first-325/live-after-write-2026-12-07.json").read_text())

def adapt():
    names = {s["id"]: s["name"] for s in L["first"]}
    B.OUT, B.PICS, B.POINTS, B.PORT, B.SPARE = W, W / "pictures", W / "points.json", PORT, 3
    B.PER_SHEET = 3
    B.published = lambda sid: L["ann"][sid]                  # live placement centres the modern view (conservative)
    B.sheet_names = lambda: names
    def size(s):
        f = ROOT / "relief-325" / f"{s}.json"
        if f.exists(): return [json.loads(f.read_text())[k] for k in ("w", "h")]
        sys.path.insert(0, str(REPO / "work/core")); from vma_core import iiif as T
        i = T.get_image_info(f"https://iiif.maparchive.vn/iiif/{s}"); return [i["width"], i["height"]]
    _sz = {}
    def sizes():
        if not _sz:
            d = json.loads((W / "draw.json").read_text()); want = [r["sheet"] for r in d["sheets"]] + d["reserve"][:3]
            _sz.update({s: size(s) for s in want})
        return _sz
    B.sheet_sizes = sizes
    return names

def draw():
    out = W / "draw.json"; assert not out.exists(), "the draw is made once"
    names = adapt(); R = json.loads(RUN.read_text())
    earlier = set(json.loads((ROOT / "grid-test-325/points.json").read_text())["sheets"])
    ids = {v["sheet"]: n for n, v in R["placed"].items()}
    pop = sorted(s for s in ids if s not in earlier)
    order = random.Random(SEED).sample(pop, len(pop))
    W.mkdir(exist_ok=True); (W / ".gitignore").write_text("*\n!draw.json\n")
    out.write_text(json.dumps({"seed": SEED, "routing_sha": hashlib.sha256(RUN.read_bytes()).hexdigest()[:12], "population": len(pop),
                               "excluded_earlier": len(earlier & set(ids)), "sheets": [{"sheet": s, "name": ids[s]} for s in order[:N]],
                               "reserve": order[N:]}, indent=1, ensure_ascii=False))
    print("population", len(pop), "excluded", len(earlier & set(ids)))
    for i, s in enumerate(order[:N], 1): print(i, ids[s])

if __name__ == "__main__":
    c = sys.argv[1]
    if c == "draw": draw()
    else:
        if c == "fetch":                       # IPv6 to the tile host hangs (13 Dec): IPv4 only
            import socket
            _g = socket.getaddrinfo
            def _v4(*a, **k):
                k["family"] = socket.AF_INET
                if len(a) > 2: a = a[:2] + a[3:]
                return _g(*a, **k)
            socket.getaddrinfo = _v4
        adapt(); {"fetch": B.fetch, "serve": B.serve}[c]()
