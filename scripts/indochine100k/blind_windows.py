"""Fresh blind clicks for the river-patch warning (rule: docs/research/blind-test-windows.md). Page, clicks and pictures
are blind_harm_325's; this file draws, hides the names, and scores the live annotations once.
  PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/indochine100k/blind_windows.py draw
  ... VMA_TILES_R2=1 ... fetch   (half-size pictures, tiles host only)
  ... serve                      (http://127.0.0.1:8837)
  ... score                      (once, when the sitting is over)
Run from the vma-indochine root."""
import json, random, sys
import numpy as np
import blind_mixed as M
import why_off_labels as Y

M.W, M.SEED, M.PORT, M.EVERY, M.REPEATS = M.ROOT / "blind-windows", "windows", 8837, 3, 4
W, B, RT = M.W, M.B, M.RT
# group -> (drawn, spares)
N = {"warned, no ground survey": (5, 2), "warned, other": (5, 2), "not warned, no ground survey": (3, 1), "not warned, other": (2, 1)}

def live():
    return json.loads((M.ROOT / "live-compare/live.json").read_text())["2nd"]

def draw():
    out = W / "draw.json"; assert not out.exists(), "the draw is made once"
    L = live(); seen = M.clicked()
    win = json.loads((M.ROOT / "river-check/windows-all.json").read_text())
    names = {r["sheet"]: r["name"] for r in json.loads((M.ROOT / "river-check/sweep.json").read_text()) if r["ed"] == "2nd"}
    cards = json.loads((M.ROOT / "scout-cards-561.json").read_text())
    pop = {g: [] for g in N}
    for r in L["rows"]:
        s = r["id"]
        if r["status"] != "public" or s in seen or s not in win or s not in L["ann"] or names.get(s) not in cards: continue
        fires = Y.half_over(win[s])
        if not fires and sum(w is not None for w in win[s]) < 2: continue
        kinds = set(cards[names[s]]["survey_kinds"]); none = bool(kinds) and not kinds & M.SURVEY
        pop[f"{'warned' if fires else 'not warned'}, {'no ground survey' if none else 'other'}"].append(s)
    groups, reserve = {}, {}
    for g, (n, spare) in N.items():
        pick = random.Random(f"{M.SEED}:{g}").sample(sorted(pop[g]), n + spare); groups[g], reserve[g] = pick[:n], pick[n:]
    order = [s for v in groups.values() for s in v]; random.Random(f"{M.SEED}:order").shuffle(order)
    W.mkdir(exist_ok=True); (W / ".gitignore").write_text("*\n!draw.json\n!.gitignore\n")
    out.write_text(json.dumps(dict(seed=M.SEED, population={g: len(v) for g, v in pop.items()}, groups=groups, reserve_by=reserve,
                                   reserve=[s for v in reserve.values() for s in v], order=order,
                                   names={s: names[s] for v in list(groups.values()) + list(reserve.values()) for s in v}), indent=1, ensure_ascii=False))
    print("population", {g: len(v) for g, v in pop.items()})

def queue(points=None):
    """The drawn order, plus the next spare of the same group for each sheet left with fewer than 2 points."""
    d = json.loads((W / "draw.json").read_text()); q = list(d["order"])
    if points:
        used = {g: 0 for g in N}; i = 0
        while i < len(q):
            v = points["sheets"].get(q[i], {})
            g = next(g for g in N if q[i] in d["groups"][g] or q[i] in d["reserve_by"][g])
            if v.get("done") and len(v["pairs"]) < 2 and used[g] < len(d["reserve_by"][g]):
                q.append(d["reserve_by"][g][used[g]]); used[g] += 1
            i += 1
    return q

def setup():
    d = json.loads((W / "draw.json").read_text()); L = live()
    ids = d["order"] + d["reserve"]
    ann = {s: L["ann"][s] for s in ids}
    sizes = {s: [a["items"][0]["target"]["source"]["width"], a["items"][0]["target"]["source"]["height"]] for s, a in ann.items()}
    B.OUT, B.PICS, B.POINTS, B.PORT, B.SPARE, B.SEED, B.PER_SHEET = W, W / "pictures", W / "points.json", M.PORT, len(d["reserve"]), M.SEED, 3
    B.published = lambda sid: ann[sid]
    B.sheet_names = lambda: {s: f"sheet {n:02d}" for n, s in enumerate(ids, 1)}       # names hidden
    B.sheet_sizes = lambda: sizes
    M.queue = queue
    B.queue, B.repeat_due, B.undo_is_repeat, B.reset_repeats = queue, M.repeat_due, M.undo_is_repeat, M.reset_repeats
    return d, ann

def score():
    out = W / "score.json"; assert not out.exists(), "scored once"
    d, ann = setup(); P = json.loads((W / "points.json").read_text())
    rows, left = [], []
    for sid, v in P["sheets"].items():
        g = next(g for g in N if sid in d["groups"][g] or sid in d["reserve_by"][g])
        if len(v["pairs"]) < 2:
            if v.get("done"): left.append(d["names"][sid])
            continue
        pix = np.array([p["pixel"] for p in v["pairs"]], float); lat, lon = np.array([p["modern"] for p in v["pairs"]], float).T
        vec = RT.bonne(B.warp(ann[sid])(pix)) - RT.bonne(np.c_[lon, lat]); miss = np.hypot(*vec.T)
        rows.append(dict(sheet=sid, name=d["names"][sid], group=g, points=len(pix), miss=round(float(np.median(miss))), each=[round(float(x)) for x in miss]))
    warned = [r for r in rows if r["group"].startswith("warned")]; quiet = [r for r in rows if not r["group"].startswith("warned")]
    a, b = sum(r["miss"] > 600 for r in warned), sum(r["miss"] > 600 for r in quiet)
    verdict = "no verdict: too few scored" if len(warned) < 8 or len(quiet) < 4 else "holds" if a >= 5 and b <= 1 else "does not hold"
    rep = []
    for r in P["repeat_done"]:
        s, i = r["of"]; m = P["sheets"][s]["pairs"][i]["modern"]
        rep.append(float(B.metres(np.array([[m[1], m[0]]]), r["modern"][0], r["modern"][1])[0]))
    other = [r for r in warned if r["group"] == "warned, other"]
    j = dict(warned_scored=len(warned), warned_bad=a, quiet_scored=len(quiet), quiet_bad=b, warned_other_bad=f"{sum(r['miss'] > 600 for r in other)} of {len(other)}",
             verdict=verdict, repeats_m=[round(x) for x in rep], void=sum(x > 500 for x in rep) > 1, left=left, rows=rows)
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
