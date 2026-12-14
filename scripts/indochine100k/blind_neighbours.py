"""Blind clicks on the neighbours of two flagged sheets (rule: docs/research/blind-test-neighbours.md). Page, clicks and
pictures are blind_harm_325's; this file sets the four sheets, hides the names, and scores the live annotations once.
  PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/indochine100k/blind_neighbours.py draw
  ... VMA_TILES_R2=1 ... fetch   (half-size pictures, tiles host only)
  ... serve                      (http://127.0.0.1:8836)
  ... score                      (once, when the sitting is over)
Run from the vma-indochine root."""
import json, random, sys
import numpy as np
import blind_mixed as M

M.W, M.SEED, M.PORT, M.EVERY, M.REPEATS = M.ROOT / "blind-neighbours", "neighbours", 8836, 1, 3
W, B, RT = M.W, M.B, M.RT
OF = {"Attopeu (W)": "Attopeu (E)", "Ban Keng Say (E)": "Attopeu (E)", "Srépok (E)": "Bô Kheo (E)", "Bô Kham (W)": "Bô Kheo (E)"}
SHIFT = {"Attopeu (E)": (-1002, -278), "Bô Kheo (E)": (-541, -206)}       # east, north: median blind offset, 15 Dec

def live():
    return json.loads((M.ROOT / "live-compare/live.json").read_text())["2nd"]

def draw():
    out = W / "draw.json"; assert not out.exists(), "the draw is made once"
    S = json.loads((M.ROOT / "river-check/sweep.json").read_text())
    ids = {r["name"]: r["sheet"] for r in S if r["ed"] == "2nd" and r["name"] in OF}; assert len(ids) == len(OF)
    order = sorted(ids.values()); random.Random(f"{M.SEED}:order").shuffle(order)
    W.mkdir(exist_ok=True); (W / ".gitignore").write_text("*\n!draw.json\n!.gitignore\n")
    out.write_text(json.dumps(dict(seed=M.SEED, order=order, reserve=[], names={s: n for n, s in ids.items()}), indent=1, ensure_ascii=False))
    print(len(order), "sheets")

def queue(points=None):
    return json.loads((W / "draw.json").read_text())["order"]

def setup():
    d = json.loads((W / "draw.json").read_text()); L = live()
    ann = {s: L["ann"][s] for s in d["order"]}
    sizes = {s: [a["items"][0]["target"]["source"]["width"], a["items"][0]["target"]["source"]["height"]] for s, a in ann.items()}
    B.OUT, B.PICS, B.POINTS, B.PORT, B.SPARE, B.SEED, B.PER_SHEET = W, W / "pictures", W / "points.json", M.PORT, 0, M.SEED, 3
    B.published = lambda sid: ann[sid]
    B.sheet_names = lambda: {s: f"sheet {n:02d}" for n, s in enumerate(d["order"], 1)}       # names hidden
    B.sheet_sizes = lambda: sizes
    M.queue = queue
    B.queue, B.repeat_due, B.undo_is_repeat, B.reset_repeats = queue, M.repeat_due, M.undo_is_repeat, M.reset_repeats
    return d, ann

def score():
    out = W / "score.json"; assert not out.exists(), "scored once"
    d, ann = setup(); P = json.loads((W / "points.json").read_text())
    rows = []
    for sid, v in P["sheets"].items():
        name = d["names"][sid]; of = OF[name]
        if len(v["pairs"]) < 2: rows.append(dict(name=name, of=of, points=len(v["pairs"]), reading="not scored")); continue
        pix = np.array([p["pixel"] for p in v["pairs"]], float); lat, lon = np.array([p["modern"] for p in v["pairs"]], float).T
        vec = RT.bonne(B.warp(ann[sid])(pix)) - RT.bonne(np.c_[lon, lat]); miss = float(np.median(np.hypot(*vec.T)))
        near = int((np.hypot(*(vec - SHIFT[of]).T) <= 400).sum()); mid = np.median(vec, 0)
        reading = "in place" if miss <= 300 else "same shift" if near >= 2 else "off, another way"
        rows.append(dict(name=name, of=of, points=len(pix), miss=round(miss), east=round(float(mid[0])), north=round(float(mid[1])),
                         near_neighbour_shift=near, each=[[round(float(e)), round(float(n))] for e, n in vec], reading=reading))
    rep = []
    for r in P["repeat_done"]:
        s, i = r["of"]; a = P["sheets"][s]["pairs"][i]["modern"]
        rep.append(float(B.metres(np.array([[a[1], a[0]]]), r["modern"][0], r["modern"][1])[0]))
    j = dict(rows=rows, repeats_m=[round(x) for x in rep], void=sum(x > 500 for x in rep) > 1)
    out.write_text(json.dumps(j, indent=1, ensure_ascii=False))
    print(json.dumps(j, indent=1, ensure_ascii=False))

if __name__ == "__main__":
    c = sys.argv[1]
    if c == "draw": draw()
    elif c == "score": score()
    else:
        if c == "fetch":                       # IPv6 to the tile host hangs (13 Dec): IPv4 only
            import socket
            _g = socket.getaddrinfo
            def _v4(*a, **k):
                k["family"] = socket.AF_INET
                if len(a) > 2: a = a[:2] + a[3:]
                return _g(*a, **k)
            socket.getaddrinfo = _v4
        setup(); {"fetch": B.fetch, "serve": B.serve}[c]()
