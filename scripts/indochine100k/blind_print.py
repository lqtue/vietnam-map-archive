"""Blind test of the sheets placed from the print alone (rule: docs/research/blind-test-print.md). Page, clicks, pictures
and placements are blind_mixed's; this file draws by survey group and scores once.
  PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/indochine100k/blind_print.py draw
  ... VMA_TILES_R2=1 ... fetch   (half-size pictures, tiles host only)
  ... serve                      (http://127.0.0.1:8834)
  ... score                      (once, when the sitting is over)
Run from the vma-indochine root."""
import collections, hashlib, json, math, random, sys
import numpy as np
from scipy.stats import binomtest
import blind_mixed as M

M.W, M.SEED, M.PORT, M.EVERY, M.REPEATS = M.ROOT / "blind-print", "print1", 8834, 5, 6
W, B, RT = M.W, M.B, M.RT
N = 30
SHOWN = ("blind-561", "harm-test-325", "grid-test-325", "blind-mixed")

def groups():
    """group -> eligible sheet ids: placed from the print by the run, never shown in an earlier blind test."""
    P1, P2 = M.placed("1st"), M.placed("2nd")
    shown = set()
    for f in SHOWN: shown |= set(json.loads((M.ROOT / f / "points.json").read_text())["sheets"])
    c1 = json.loads((M.ROOT / "scout-cards-325.json").read_text()); c2 = json.loads((M.ROOT / "scout-cards-561.json").read_text())
    out = collections.defaultdict(list)
    for sid, (_, v) in P1.items():
        if v["how"] != "automatic" or sid in shown: continue
        y = c1.get(sid, {}).get("edition_year")
        out["1st " + ("year unread" if not y else "before 1920" if y < 1920 else "1920-29" if y < 1930 else "1930 on")].append(sid)
    for sid, (name, _) in P2.items():
        if sid in shown: continue
        k = set(c2.get(name, {}).get("survey_kinds", [])); ground = bool(k & M.SURVEY); air = bool(k - M.SURVEY)
        out["2nd " + ("ground only" if ground and not air else "ground + air" if ground else "no ground" if air else "not read")].append(sid)
    return {g: sorted(s) for g, s in sorted(out.items())}

def draw():
    out = W / "draw.json"; assert not out.exists(), "the draw is made once"
    G = groups(); total = sum(map(len, G.values()))
    quota = {g: N * len(s) / total for g, s in G.items()}; n = {g: int(q) for g, q in quota.items()}
    for g in sorted(G, key=lambda g: (n[g] - quota[g], g))[:N - sum(n.values())]: n[g] += 1      # largest remainder
    take, spare = {}, {}
    for g, s in G.items():
        s = random.Random(f"{M.SEED}:{g}").sample(s, len(s)); r = math.ceil(n[g] / 3)
        take[g], spare[g] = s[:n[g]], s[n[g]:n[g] + r]
    rng = random.Random(f"{M.SEED}:order")
    keyed = [((i + rng.random()) / len(s), x) for s in take.values() for i, x in enumerate(s)]
    W.mkdir(exist_ok=True); (W / ".gitignore").write_text("*\n!draw.json\n!.gitignore\n")
    names = {s: nm for ed in ("1st", "2nd") for s, (nm, _) in M.placed(ed).items()}
    ids = [s for g in (take, spare) for x in g.values() for s in x]
    out.write_text(json.dumps(dict(seed=M.SEED, run={ed: hashlib.sha256((M.RUN / f"indochine-100k-{ed}/routing.json").read_bytes()).hexdigest()[:12] for ed in ("1st", "2nd")},
                                   population={g: len(s) for g, s in G.items()}, groups=take, spares=spare,
                                   reserve=[s for x in spare.values() for s in x], order=[s for _, s in sorted(keyed)],
                                   names={s: names[s] for s in ids}), indent=1, ensure_ascii=False))
    for g, s in G.items(): print(f"{g:20} {len(s):3} eligible, {n[g]} drawn, {len(spare[g])} spare")

def queue(points=None):
    """The drawn order, plus the next spare of the same group for each sheet left with fewer than 2 points."""
    d = json.loads((W / "draw.json").read_text()); q = list(d["order"])
    if points:
        group = {s: g for k in ("groups", "spares") for g, x in d[k].items() for s in x}
        used = collections.Counter(); i = 0
        while i < len(q):
            v = points["sheets"].get(q[i], {}); g = group[q[i]]
            if v.get("done") and len(v["pairs"]) < 2 and used[g] < len(d["spares"][g]):
                q.append(d["spares"][g][used[g]]); used[g] += 1
            i += 1
    return q

M.queue = queue

def score():
    out = W / "score.json"; assert not out.exists(), "scored once"
    d, names, bodies, sizes = M.setup(); P = json.loads((W / "points.json").read_text())
    S = RT.sheets(); shift = np.array(RT.P["shift_m"]); P1 = M.placed("1st")
    group = {s: g for k in ("groups", "spares") for g, x in d[k].items() for s in x}
    rows, left = [], []
    for sid, v in P["sheets"].items():
        if len(v["pairs"]) < 2:
            if v.get("done"): left.append(sid)
            continue
        pix = np.array([p["pixel"] for p in v["pairs"]], float); lat, lon = np.array([p["modern"] for p in v["pairs"]], float).T
        if sid in P1:
            f, _ = RT.place(S[sid]); e = np.hypot(*(RT.bonne(np.c_[lon, lat]) - (f(pix) + shift)).T)
        else:
            e = B.metres(B.warp(bodies[sid])(pix), lat, lon)
        rows.append(dict(sheet=sid, name=names[sid], group=group[sid], points=len(pix), miss=round(float(np.median(e)), 1)))
    def summary(r, nleft):
        if not r: return dict(scored=0, left=nleft)
        m = np.array([x["miss"] for x in r]); k = int((m > 600).sum())
        rng = np.random.default_rng(561)
        lo, hi = np.percentile([np.median(rng.choice(m, len(m))) for _ in range(10000)], [2.5, 97.5])
        c = binomtest(k, len(m)).proportion_ci(method="exact")
        return dict(scored=len(m), left=nleft, median_m=round(float(np.median(m))), interval_m=[round(float(lo)), round(float(hi))],
                    over_600=k, over_600_share_interval=[round(float(c.low), 3), round(float(c.high), 3)], over_600_with_left=f"{k + nleft} of {len(m) + nleft}")
    res = summary(rows, len(left))
    res["verdict"] = "no verdict: fewer than 25 sheets" if len(rows) < 25 else "pass" if res["median_m"] <= 300 and res["interval_m"][1] <= 400 and res["over_600"] <= .2 * len(rows) else "fail"
    by = {key: {g: summary([r for r in rows if f(r["group"]) == g], sum(f(group[s]) == g for s in left)) for g in sorted({f(x) for x in group.values()})}
          for key, f in (("by_edition", lambda g: g.split()[0]), ("by_group", lambda g: g))}
    rep = []
    for r in P["repeat_done"]:
        s, i = r["of"]; a = P["sheets"][s]["pairs"][i]["modern"]
        rep.append(float(B.metres(np.array([[a[1], a[0]]]), r["modern"][0], r["modern"][1])[0]))
    j = dict(all=res, **by, repeats_m=[round(x) for x in rep], void=bool(rep) and sum(x > 500 for x in rep) > len(rep) / 4, rows=rows)
    out.write_text(json.dumps(j, indent=1, ensure_ascii=False))
    print(json.dumps({k: v for k, v in j.items() if k != "rows"}, indent=1, ensure_ascii=False))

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
        M.setup(); {"fetch": B.fetch, "serve": B.serve}[c]()
