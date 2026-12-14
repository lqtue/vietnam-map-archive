"""Blind clicks on the sheets the river check flags (rule: docs/research/blind-test-flags.md). Page, clicks and pictures
are blind_harm_325's; this file draws, hides the names, and scores the live annotations once.
  PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/indochine100k/blind_flags.py draw
  ... VMA_TILES_R2=1 ... fetch   (half-size pictures, tiles host only)
  ... serve                      (http://127.0.0.1:8835)
  ... score                      (once, when the sitting is over)
Run from the vma-indochine root."""
import json, random, sys
import numpy as np
import blind_mixed as M

M.W, M.SEED, M.PORT, M.EVERY, M.REPEATS = M.ROOT / "blind-flags", "flags", 8835, 3, 4
W, B, RT = M.W, M.B, M.RT
FLAGGED = ["Poste Deshayes (W)", "Cheom Ksan (E)", "Bô Kheo (W)", "Attopeu (E)", "Bô Kheo (E)"]
N_CONTROL, N_SPARE = 7, 4

def data():
    L = json.loads((M.ROOT / "live-compare/live.json").read_text())
    S = json.loads((M.ROOT / "river-check/sweep.json").read_text())
    return L, S

def draw():
    out = W / "draw.json"; assert not out.exists(), "the draw is made once"
    L, S = data(); pub = {r["id"] for r in L["2nd"]["rows"] if r["status"] == "public"}
    cards = json.loads((M.ROOT / "scout-cards-561.json").read_text())
    shown = set()
    for f in ("blind-561", "harm-test-325", "grid-test-325", "blind-mixed", "blind-print"):
        shown |= set(json.loads((M.ROOT / f / "points.json").read_text())["sheets"])
    air = lambda n: n in cards and cards[n]["survey_kinds"] and not set(cards[n]["survey_kinds"]) & M.SURVEY
    by = {r["name"]: r["sheet"] for r in S if r["ed"] == "2nd" and r["sheet"] in pub}
    flagged = [by[n] for n in FLAGGED]; assert not set(flagged) & shown
    pop = sorted(r["sheet"] for r in S if r["ed"] == "2nd" and r["sheet"] in pub and r["sheet"] not in shown and r.get("off", 999) <= 300 and air(r["name"]))
    pick = random.Random(f"{M.SEED}:controls").sample(pop, N_CONTROL + N_SPARE)
    order = flagged + pick[:N_CONTROL]; random.Random(f"{M.SEED}:order").shuffle(order)
    W.mkdir(exist_ok=True); (W / ".gitignore").write_text("*\n!draw.json\n!.gitignore\n")
    names = {r["sheet"]: r["name"] for r in S}
    out.write_text(json.dumps(dict(seed=M.SEED, population=len(pop), flagged=flagged, controls=pick[:N_CONTROL], reserve=pick[N_CONTROL:],
                                   order=order, names={s: names[s] for s in order + pick[N_CONTROL:]}), indent=1, ensure_ascii=False))
    print(len(flagged), "flagged,", N_CONTROL, "controls of", len(pop), ",", N_SPARE, "spares")

def queue(points=None):
    """The drawn order, plus the next spare for each control left with fewer than 2 points."""
    d = json.loads((W / "draw.json").read_text()); q = list(d["order"])
    if points:
        controls = set(d["controls"]) | set(d["reserve"]); used = 0; i = 0
        while i < len(q):
            v = points["sheets"].get(q[i], {})
            if q[i] in controls and v.get("done") and len(v["pairs"]) < 2 and used < len(d["reserve"]):
                q.append(d["reserve"][used]); used += 1
            i += 1
    return q

def setup():
    d = json.loads((W / "draw.json").read_text()); L, _ = data()
    ann = {s: L["2nd"]["ann"][s] for s in d["order"] + d["reserve"]}
    sizes = {s: [a["items"][0]["target"]["source"]["width"], a["items"][0]["target"]["source"]["height"]] for s, a in ann.items()}
    B.OUT, B.PICS, B.POINTS, B.PORT, B.SPARE, B.SEED, B.PER_SHEET = W, W / "pictures", W / "points.json", M.PORT, len(d["reserve"]), M.SEED, 3
    B.published = lambda sid: ann[sid]
    B.sheet_names = lambda: {s: f"sheet {n:02d}" for n, s in enumerate(d["order"] + d["reserve"], 1)}       # names hidden
    B.sheet_sizes = lambda: sizes
    M.queue = queue
    B.queue, B.repeat_due, B.undo_is_repeat, B.reset_repeats = queue, M.repeat_due, M.undo_is_repeat, M.reset_repeats
    return d, ann

def score():
    out = W / "score.json"; assert not out.exists(), "scored once"
    d, ann = setup(); P = json.loads((W / "points.json").read_text()); _, S = data()
    river = {r["sheet"]: np.array([r["east"], r["north"]], float) for r in S if "off" in r}
    rows, left = [], []
    for sid, v in P["sheets"].items():
        kind = "flagged" if sid in d["flagged"] else "control"
        if len(v["pairs"]) < 2:
            if v.get("done"): left.append(d["names"][sid])
            continue
        pix = np.array([p["pixel"] for p in v["pairs"]], float); lat, lon = np.array([p["modern"] for p in v["pairs"]], float).T
        vec = RT.bonne(B.warp(ann[sid])(pix)) - RT.bonne(np.c_[lon, lat]); miss = np.hypot(*vec.T); mid = np.median(vec, 0)
        rows.append(dict(sheet=sid, name=d["names"][sid], kind=kind, points=len(pix), miss=round(float(np.median(miss)), 1),
                         each=[round(float(x)) for x in miss], click_east=round(float(mid[0])), click_north=round(float(mid[1])),
                         river_east=round(float(river[sid][0])), river_north=round(float(river[sid][1])), gap_to_river=round(float(np.hypot(*(mid - river[sid]))))))
    F = [r for r in rows if r["kind"] == "flagged"]; C = [r for r in rows if r["kind"] == "control"]
    conf = sum(r["miss"] > 600 for r in F); bad = sum(r["miss"] > 600 for r in C)
    verdict = "no verdict: fewer than 4 flagged sheets scored" if len(F) < 4 else "hold" if conf >= 4 and bad <= 1 else "do not hold"
    rep = []
    for r in P["repeat_done"]:
        s, i = r["of"]; a = P["sheets"][s]["pairs"][i]["modern"]
        rep.append(float(B.metres(np.array([[a[1], a[0]]]), r["modern"][0], r["modern"][1])[0]))
    j = dict(flagged_scored=len(F), confirmed=conf, controls_scored=len(C), controls_over_600=bad, agree_with_river=sum(r["gap_to_river"] <= 500 for r in F),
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
