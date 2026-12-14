#!/usr/bin/env python3
"""Two blind tests in one sitting (rule: docs/research/blind-test-source-and-typed.md). The page, clicks and pictures are
blind_harm_325's; this file draws the sheets, spreads the repeats, and scores once. Pictures stay out of the repository.
  PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/indochine100k/blind_mixed.py draw | estimate
  ... VMA_TILES_R2=1 ... fetch   (half-size pictures, tiles host only)
  ... serve                      (http://127.0.0.1:8833)
  ... score                      (once, when the sitting is over)
Run from the vma-indochine root."""
import glob, hashlib, json, math, random, sys
from pathlib import Path
import numpy as np
import blind_harm_325 as B
from vma_place import route_325 as RT

REPO = Path(__file__).resolve().parents[2]; ROOT = REPO / "work/indochine-100k"; W = ROOT / "blind-mixed"
RUN = REPO / "work/placement/runs/indochine-100k/2026-12-14-corpus-f"
SEED, PORT, PER_ARM, SPARES, EVERY, REPEATS = "blind2", 8833, 20, 5, 9, 8
FLAG = {"sketch from air photos", "photo mosaic"}; SURVEY = {"régulier", "irrégulier"}

def placed(ed):
    return {v["sheet"]: (n, v) for n, v in json.loads((RUN / f"indochine-100k-{ed}/routing.json").read_text())["placed"].items()}

BLIND = ("blind-561", "harm-test-325", "grid-test-325")          # the earlier blind tests

def clicked(folders=None):
    """Sheets that already hold a ground click: in any points file, or only in the named folders."""
    seen = set()
    for f in glob.glob(str(ROOT / "*points*.json")) + glob.glob(str(ROOT / "*/*points*.json")):
        if Path(f).parent == W or (folders and Path(f).parent.name not in folders): continue
        j = json.loads(Path(f).read_text())
        if not isinstance(j, dict): continue
        for k, v in (j.get("sheets") if isinstance(j.get("sheets"), dict) else j).items():
            if isinstance(v, dict) and v.get("pairs"): seen.add(k)
    return seen

def draw():
    out = W / "draw.json"; assert not out.exists(), "the draw is made once"
    used = clicked(); P1, P2 = placed("1st"), placed("2nd")
    cards = json.loads((ROOT / "scout-cards-561.json").read_text())
    flag = lambda n: bool(set(cards[n]["survey_kinds"]) & FLAG) and not set(cards[n]["survey_kinds"]) & SURVEY
    arms = {}
    for arm, want in (("F", True), ("U", False)):
        pop = sorted(s for s, (n, _) in P2.items() if s not in used and n in cards and flag(n) is want)
        arms[arm] = random.Random(f"{SEED}:{arm}").sample(pop, len(pop))
    T = sorted(s for s, (n, v) in P1.items() if v["how"] != "automatic" and s not in clicked(BLIND))
    T = random.Random(f"{SEED}:T").sample(T, len(T))
    groups = {"F": arms["F"][:PER_ARM], "U": arms["U"][:PER_ARM], "T": T}
    rng = random.Random(f"{SEED}:order")       # even spread: each group's i-th sheet sits near (i + u) / size
    keyed = [((i + rng.random()) / len(g), s) for g in groups.values() for i, s in enumerate(g)]
    W.mkdir(exist_ok=True); (W / ".gitignore").write_text("*\n!draw.json\n!.gitignore\n")
    names = {s: n for P in (P1, P2) for s, (n, _) in P.items()}
    out.write_text(json.dumps(dict(seed=SEED, run={ed: hashlib.sha256((RUN / f"indochine-100k-{ed}/routing.json").read_bytes()).hexdigest()[:12] for ed in ("1st", "2nd")},
                                   population={"F": len(arms["F"]), "U": len(arms["U"]), "T": len(T)}, groups=groups,
                                   reserve_F=arms["F"][PER_ARM:], reserve_U=arms["U"][PER_ARM:],
                                   reserve=arms["F"][PER_ARM:PER_ARM + SPARES] + arms["U"][PER_ARM:PER_ARM + SPARES],
                                   order=[s for _, s in sorted(keyed)], names={s: names[s] for g in groups.values() for s in g}), indent=1, ensure_ascii=False))
    print({k: len(v) for k, v in groups.items()}, "of", {"F": len(arms["F"]), "U": len(arms["U"]), "T": len(T)})

def queue(points=None):
    """The drawn order, plus the next spare of the same arm for each arm sheet left with fewer than 2 points."""
    d = json.loads((W / "draw.json").read_text()); gone = set(d.get("removed", []))     # test A, stopped 14 Dec
    q = [s for s in d["order"] if s not in gone]
    if points and not gone:
        used = {"F": 0, "U": 0}; i = 0
        while i < len(q):
            v = points["sheets"].get(q[i], {})
            arm = next((a for a in ("F", "U") if q[i] in d["groups"][a] or q[i] in d[f"reserve_{a}"]), None)
            if arm and v.get("done") and len(v["pairs"]) < 2 and used[arm] < SPARES:
                q.append(d[f"reserve_{arm}"][used[arm]]); used[arm] += 1
            i += 1
    return q

def repeat_due(P, done):
    """One second look after every EVERY finished sheets (and the rest at the end), drawn from the points clicked so far."""
    want = min(REPEATS, done // EVERY if done < len(queue(P)) else REPEATS)
    if len(P["repeat"]) < want:
        every = sorted((s, i) for s, v in P["sheets"].items() for i in range(len(v["pairs"])) if [s, i] not in [list(r) for r in P["repeat"]])
        if every: P["repeat"].append(list(random.Random(f"{SEED}:repeat:{len(P['repeat'])}").choice(every)))
    return len(P["repeat_done"]) < len(P["repeat"])

def undo_is_repeat(P):
    if not P["repeat_done"]: return False
    if not P["log"]: return True
    sid, what = P["log"][-1]
    pairs = P["sheets"][sid]["pairs"]
    return what == "point" and bool(pairs) and P["repeat_done"][-1]["t"] > pairs[-1]["t"]

def reset_repeats(P):
    P["repeat"] = [r["of"] for r in P["repeat_done"]]

def warper_body(px, lonlat, frame, kind):
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in frame)
    return {"items": [{"body": {"features": [{"properties": {"resourceCoords": [float(a), float(b)]}, "geometry": {"coordinates": [float(c), float(d)]}}
                                             for (a, b), (c, d) in zip(px, lonlat)], "transformation": kind},
                       "target": {"selector": {"value": f'<svg><polygon points="{pts}" /></svg>'}}}]}

def setup():
    """Point the page module at this draw and the run's own placements."""
    d = json.loads((W / "draw.json").read_text()); P1, P2 = placed("1st"), placed("2nd")
    for ed in ("1st", "2nd"):
        assert hashlib.sha256((RUN / f"indochine-100k-{ed}/routing.json").read_bytes()).hexdigest()[:12] == d["run"][ed], "the run changed"
    trial = {t["sheet"]: t for t in json.loads((ROOT / "grid-trial-561-refined.json").read_text())["sheets"]}
    sizes2 = json.loads((ROOT / "publish-561-sizes.json").read_text())
    S = RT.sheets(); shift = np.array(RT.P["shift_m"]); bodies = {}; sizes = {}
    ids = [s for g in d["groups"].values() for s in g] + d["reserve"]
    for sid in ids:
        if sid in P2:
            g = P2[sid][1]["gcps"]; c = trial[sid]["corners"]
            frame = [c[k] for k in ("NW", "NE", "SE", "SW") if k in c]
            bodies[sid] = warper_body([x["pixel"] for x in g], [x["lonlat"] for x in g], frame, {"type": "thinPlateSpline"}); sizes[sid] = sizes2[sid]
        else:
            s = S[sid]; f, _ = RT.place(s)
            base = f(np.array([[0, 0], [1000, 0], [0, 1000]], float))                     # the affine, read back as matrix
            A = np.c_[base[1] - base[0], base[2] - base[0]] / 1000
            frame = [np.linalg.solve(A, np.array(s["rect"][k]) - base[0]) for k in ("NW", "NE", "SE", "SW")]
            u, v = np.meshgrid([0, .5, 1], [0, .5, 1])
            px = [(np.array(frame[0]) * (1 - a) * (1 - b) + frame[1] * a * (1 - b) + frame[2] * a * b + frame[3] * (1 - a) * b) for a, b in zip(u.ravel(), v.ravel())]
            x, y = (f(np.array(px)) + shift).T
            lon, lat = RT.FWD.transform(x, y, direction="INVERSE")
            bodies[sid] = warper_body(px, list(zip(lon, lat)), frame, {"type": "thinPlateSpline"})
            meta = ROOT / "relief-325" / f"{sid}.json"
            if meta.exists(): m = json.loads(meta.read_text()); sizes[sid] = [m["w"], m["h"]]
            else:
                sys.path.insert(0, str(REPO / "work/core")); from vma_core import iiif as T
                i = T.get_image_info(f"https://iiif.maparchive.vn/iiif/{sid}"); sizes[sid] = [i["width"], i["height"]]
    B.OUT, B.PICS, B.POINTS, B.PORT, B.SPARE, B.SEED, B.PER_SHEET = W, W / "pictures", W / "points.json", PORT, len(d["reserve"]), SEED, 3
    B.published = lambda sid: bodies[sid]
    names = {s: n for P in (P1, P2) for s, (n, _) in P.items()}
    B.sheet_names = lambda: names
    B.sheet_sizes = lambda: sizes
    B.queue, B.repeat_due, B.undo_is_repeat, B.reset_repeats = queue, repeat_due, undo_is_repeat, reset_repeats
    return d, names, bodies, sizes

def estimate():
    d, names, bodies, sizes = setup()
    ids = [s for g in d["groups"].values() for s in g] + d["reserve"]
    have = [s for s in ids if (ROOT / "approve-cache" / f"{s}.sharp.jpg").exists() or (W / "pictures" / f"{s}.jpg").exists()]
    need = [s for s in ids if s not in have]
    tiles = sum(math.ceil(sizes[s][0] / 512) * math.ceil(sizes[s][1] / 512) for s in need)
    print(f"pictures {len(ids)}, already on disk {len(have)}, to fetch {len(need)}: about {tiles + len(need)} requests to the tiles host")

def score():
    from scipy.stats import fisher_exact
    d, names, bodies, sizes = setup(); P = json.loads((W / "points.json").read_text())
    S = RT.sheets(); shift = np.array(RT.P["shift_m"]); P1 = placed("1st")
    group = {s: g for g in ("F", "U") for s in d["groups"][g] + d[f"reserve_{g}"]}; group.update({s: "T" for s in d["groups"]["T"]})
    rows, left = [], []
    for sid, v in P["sheets"].items():
        if len(v["pairs"]) < 2:
            if v.get("done"): left.append(sid)
            continue
        pix = np.array([p["pixel"] for p in v["pairs"]], float); lat, lon = np.array([p["modern"] for p in v["pairs"]], float).T
        if group[sid] == "T":
            f, _ = RT.place(S[sid]); e = np.hypot(*(RT.bonne(np.c_[lon, lat]) - (f(pix) + shift)).T)
        else:
            e = B.metres(B.warp(bodies[sid])(pix), lat, lon)
        rows.append(dict(sheet=sid, name=names[sid], group=group[sid], how=P1[sid][1]["how"] if sid in P1 else "automatic", points=len(pix), miss=round(float(np.median(e)), 1)))
    arm = {g: [r for r in rows if r["group"] == g] for g in "FUT"}
    bad = {g: sum(r["miss"] > 600 for r in arm[g]) for g in "FUT"}
    nleft = {g: sum(group[s] == g for s in left) for g in "FUT"}
    A = dict(scored={g: len(arm[g]) for g in "FU"}, bad={g: bad[g] for g in "FU"}, left={g: nleft[g] for g in "FU"},
             median_m={g: (round(float(np.median([r["miss"] for r in arm[g]]))) if arm[g] else None) for g in "FU"})
    def test(extra):
        n = {g: len(arm[g]) + extra[g] for g in "FU"}; k = {g: bad[g] + extra[g] for g in "FU"}
        if not n["F"] or not n["U"]: return None
        p = float(fisher_exact([[k["F"], n["F"] - k["F"]], [k["U"], n["U"] - k["U"]]], alternative="greater")[1])
        a, b = k["F"] / n["F"], k["U"] / n["U"]
        return dict(share_F=round(a, 3), share_U=round(b, 3), p=round(p, 4), verdict="adopt" if a >= .2 and b <= .1 and p < .05 else "kill" if a <= b else "not adopted")
    A["test"] = test({"F": 0, "U": 0}); A["with_left_as_bad"] = test(nleft)
    if min(len(arm["F"]), len(arm["U"])) < 15: A["test"] = dict(A["test"] or {}, verdict="no verdict: fewer than 15 sheets in an arm")
    T = arm["T"]; B_ = dict(scored=len(T), left=nleft["T"])
    if T:
        m = np.array([r["miss"] for r in T]); rng = np.random.default_rng(561)
        lo, hi = np.percentile([np.median(rng.choice(m, len(m))) for _ in range(10000)], [2.5, 97.5])
        B_.update(median_m=round(float(np.median(m))), interval_m=[round(float(lo)), round(float(hi))], over_600=bad["T"],
                  over_600_with_left=f"{bad['T'] + nleft['T']} of {len(T) + nleft['T']}",
                  by_how={h: dict(sheets=len(g), median_m=round(float(np.median([r["miss"] for r in g]))), over_600=sum(r["miss"] > 600 for r in g))
                          for h in sorted({r["how"] for r in T}) for g in [[r for r in T if r["how"] == h]]})
        B_["verdict"] = "no verdict: fewer than 25 sheets" if len(T) < 25 else "pass" if np.median(m) <= 300 and hi <= 400 and bad["T"] <= .2 * len(T) else "fail"
    rep = []
    for r in P["repeat_done"]:
        s, i = r["of"]; a = P["sheets"][s]["pairs"][i]["modern"]
        rep.append(float(B.metres(np.array([[a[1], a[0]]]), r["modern"][0], r["modern"][1])[0]))
    out = dict(A=A, B=B_, repeats_m=[round(x) for x in rep], void=bool(rep) and sum(x > 500 for x in rep) > len(rep) / 4, rows=rows)
    (W / "score.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=1, ensure_ascii=False))

if __name__ == "__main__":
    c = sys.argv[1]
    if c == "draw": draw()
    elif c == "estimate": estimate()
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
