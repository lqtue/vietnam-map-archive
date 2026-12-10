#!/usr/bin/env python3
"""Four-corner rebuild (both editions). Rule and pass marks: docs/research/four-corner-rebuild.md (committed before any candidate was scored).
Local only: candidates go to work/indochine-100k/four-corner-rebuild/ ; nothing is written to Allmaps, Supabase, R2 or the site. Run from the repo root.
  python3 scripts/indochine100k/four_corner_rebuild.py v2run [workers<=3]   -> v2-all.json (frozen corner_finder_v2 on the 218 1st-edition sheets, cached strips only)
  python3 scripts/indochine100k/four_corner_rebuild.py build                -> candidates C2 (2nd), A, B (1st) in <out>/{c2,a,b}/{ready,held}/ + build-*.json
  python3 scripts/indochine100k/four_corner_rebuild.py score                -> score.json (all checks, live vs candidate)"""
import json, math, sys, os
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parents[2] / "scripts/lib"))
ROOT = HERE.parents[2]
W = ROOT / "work/indochine-100k"
OUT = W / "four-corner-rebuild"
CORN = ["NW", "NE", "SE", "SW"]


_V2 = {}


def _v2_init():
    import corner_finder_v2 as V2
    _V2["cache"] = json.loads(V2.PICKS_1ST.read_text()) if V2.PICKS_1ST.exists() else {}


def _v2_one(sid):
    import corner_finder_v2 as V2
    cache = _V2["cache"]
    try:
        out, _ = V2.run_1st(sid, {sid: cache[sid]} if sid in cache else {})
        return sid, {c: {k: (list(map(float, v)) if k == "xy" else v) for k, v in r.items() if k in ("ok", "why", "xy", "se", "half")}
                     for c, r in out.items()}
    except Exception as e:
        return sid, {"error": repr(e)}


def v2run():
    import corner_finder_v2 as V2
    from multiprocessing import Pool
    workers = min(3, int(sys.argv[2]) if len(sys.argv) > 2 else 3)
    live = json.loads((W / "first-325/live-after-write-2026-12-07.json").read_text())["ann"]
    sids = sorted(live)
    res_file = OUT / "v2-all.json"
    done = json.loads(res_file.read_text()) if res_file.exists() else {}
    todo = [s for s in sids if s not in done]
    print("sheets", len(sids), "done", len(done), "todo", len(todo), flush=True)
    with Pool(workers, initializer=_v2_init) as p:
        for k, (sid, r) in enumerate(p.imap_unordered(_v2_one, todo)):
            done[sid] = r
            if k % 10 == 9:
                res_file.write_text(json.dumps(done)); print(k + 1, "of", len(todo), flush=True)
    res_file.write_text(json.dumps(done))
    print("saved", len(done))



# ---------------------------------------------------------------- inputs
LIVE1 = W / "first-325/live-after-write-2026-12-07.json"
LIVE2 = W / "publish-561-live.json"
SKIP2 = {"a43b9aba-bbd2-4157-a2af-f6e1adaaa015": "Vang Vieng (W)", "f9fc556b-8311-4e0a-8f72-fd5801b13ef1": "Quan-Ba (E)"}   # live mask and points kept (see the Result)
V2_FLOOR, V2_CEIL = 1.0, 6.0          # px: v2 moves under 1 are not applied, over 6 are listed and not applied (rule file)


def cf():
    import corner_fix_325 as CF
    return CF


def blind():
    import blind_561 as B
    return B


def load_live1():
    d = json.loads(LIVE1.read_text())
    return d["ann"], {r["id"]: r["name"] for r in d["first"]}


def load_live2():
    d = json.loads(LIVE2.read_text())["sheets"]
    return {s: v["annotation"] for s, v in d.items() if v["annotation"]}, {s: v["row"]["name"] for s, v in d.items()}


def found2():
    return json.loads((W / "corners-hand-561.json").read_text())


def grid_n(ann):
    k = len(ann["items"][0]["body"]["features"])
    n = int(round(math.sqrt(k)))
    assert n * n == k, k
    return n


def rebuild(ann, mv, nd=0):
    """as corner_fix_325.build_one, for an n x n control grid. mv: corner -> (dx, dy) px."""
    CF = cf()
    import georef_annotation as GA
    iiif, w, h = CF.size_of(ann)
    mask = CF.mask_of(ann)
    body = ann["items"][0]["body"]
    n = grid_n(ann)
    disp = {c: np.array(mv.get(c, (0.0, 0.0)), float) for c in CORN}
    gcps = []
    for idx, f in enumerate(body["features"]):
        i, j = idx % n, idx // n
        u, v = i / (n - 1), j / (n - 1)
        d = (1 - u) * (1 - v) * disp["NW"] + u * (1 - v) * disp["NE"] + (1 - u) * v * disp["SW"] + u * v * disp["SE"]
        px = np.array(f["properties"]["resourceCoords"], float) + d
        gcps.append(((px[0], px[1]), tuple(f["geometry"]["coordinates"])))
    new_mask = [(p[0] + disp[c][0], p[1] + disp[c][1]) for c, p in zip(CORN, mask)]
    outside = float(max(0, max(-p[0] for p in new_mask), max(-p[1] for p in new_mask), max(p[0] - w for p in new_mask), max(p[1] - h for p in new_mask)))
    clipped = [(min(max(x, 0), w), min(max(y, 0), h)) for x, y in new_mask]
    tr = body.get("transformation") or {"type": "thinPlateSpline"}
    return GA.annotation(iiif, w, h, gcps, clipped, tr, ndigits=nd), outside, new_mask


def checks(ann, new, outside, new_mask, mv):
    """the failed checks of rule (d). `new` is the built annotation."""
    CF, B = cf(), blind()
    mask = CF.mask_of(ann)
    why = []
    if outside > 25:
        why.append(f"mask {outside:.0f} px outside the scan")
    why += CF.side_checks(mask, new_mask)
    big = max((math.hypot(*v) for v in mv.values()), default=0.0)
    if big > 100:
        why.append(f"a corner moves {big:.0f} px")
    iiif, w, h = CF.size_of(new)
    feats = new["items"][0]["body"]["features"]
    px = np.array([q["properties"]["resourceCoords"] for q in feats], float)
    ll = np.array([q["geometry"]["coordinates"] for q in feats], float)
    if (px < 0).any() or (px[:, 0] > w).any() or (px[:, 1] > h).any():
        why.append("a control point lies outside the scan")
    f = B.warp(new)
    err = f(px) - ll
    e_m = float(np.max(np.hypot(err[:, 0] * 111320 * np.cos(np.radians(ll[:, 1])), err[:, 1] * 110574)))
    if e_m > 1.0:
        why.append(f"control points not reproduced ({e_m:.1f} m)")
    P = np.array(CF.mask_of(new)); gx = np.linspace(0, 1, 9)
    g = np.array([[(1 - u) * (1 - v) * P[0] + u * (1 - v) * P[1] + u * v * P[2] + (1 - u) * v * P[3] for u in gx] for v in gx])
    L = f(g.reshape(-1, 2)).reshape(9, 9, 2)
    de, dn = np.diff(L[:, :, 0], axis=1), np.diff(L[:, :, 1], axis=0)
    if (de <= 0).any() or (dn >= 0).any():
        why.append("warp folds")
    return why


def moves_2nd(ann, sid, found):
    mask = cf().mask_of(ann)
    return {c: (found[sid][c][0] - p[0], found[sid][c][1] - p[1]) for c, p in zip(CORN, mask)}


def looked_1st():
    return {k for k, a in cf().answers().items() if a["ans"] != "none"}


def moves_B(ann, sid, v2, looked, listed):
    """candidate A's moves plus v2 at corners Tuệ did not look at (1 px <= move <= 6 px); moves over 6 px are listed."""
    CF = cf()
    mask = CF.mask_of(ann)
    mv = CF.moves_for(sid, mask, CF.answers())
    for c, p in zip(CORN, mask):
        if (sid, c) in looked or c in mv:
            continue
        r = (v2.get(sid) or {}).get(c)
        if not r or not r.get("ok"):
            continue
        d = math.dist(r["xy"], p)
        if d > V2_CEIL:
            listed.append(dict(sid=sid, c=c, move_px=round(d, 1), live=list(p), v2=[round(x, 2) for x in r["xy"]]))
        elif d >= V2_FLOOR:
            mv[c] = (r["xy"][0] - p[0], r["xy"][1] - p[1])
    return mv


def miss(mask):
    m = np.array(mask, float)
    return float(np.linalg.norm(m[0] + m[2] - m[1] - m[3]))


def build():
    import shutil
    CF = cf()
    OUT.mkdir(exist_ok=True)
    summary = {}
    # ---- 2nd edition C2
    live2, names2 = load_live2()
    found = found2()
    sets = {"c2": [], "a": [], "b": [], "c2dec": []}
    for name in sets:
        if (OUT / name).exists():
            shutil.rmtree(OUT / name)
        for d in ("ready", "held"):
            (OUT / name / d).mkdir(parents=True)
    rows = []
    for sid, ann in sorted(live2.items()):
        if sid in SKIP2:
            rows.append(dict(id=sid, name=names2[sid], skipped=True)); continue
        mv = moves_2nd(ann, sid, found)
        new, outside, nm = rebuild(ann, mv)
        why = checks(ann, new, outside, nm, mv)
        (OUT / "c2" / ("held" if why else "ready") / f"{sid}.json").write_text(json.dumps(new, ensure_ascii=False))
        rows.append(dict(id=sid, name=names2[sid], moves={c: [round(v[0], 2), round(v[1], 2)] for c, v in mv.items()},
                         max_move_px=round(max(math.hypot(*v) for v in mv.values()), 2), held=why))
    # sensitivity (not the candidate): the same moves, pixels kept to 2 decimals instead of integers (how much of the join gap is integer rounding)
    for sid, ann in sorted(live2.items()):
        if sid in SKIP2:
            continue
        mv = moves_2nd(ann, sid, found)
        new, outside, nm = rebuild(ann, mv, nd=2)
        why = checks(ann, new, outside, nm, mv)
        (OUT / "c2dec" / ("held" if why else "ready") / f"{sid}.json").write_text(json.dumps(new, ensure_ascii=False))
    (OUT / "build-c2.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False))
    mp = np.array([math.hypot(*v) for r in rows if "moves" in r for v in r["moves"].values()])
    summary["c2"] = dict(sheets=sum("moves" in r for r in rows), skipped=[r["name"] for r in rows if r.get("skipped")], held=[(r["name"], r["held"]) for r in rows if r.get("held")],
                         corner_move_px=dict(median=round(float(np.median(mp)), 2), p90=round(float(np.percentile(mp, 90)), 2), max=round(float(mp.max()), 2)))
    # ---- 1st edition A and B
    live1, names1 = load_live1()
    v2 = json.loads((OUT / "v2-all.json").read_text())
    looked = looked_1st()
    listed = []
    for tag in ("a", "b"):
        rows = []
        for sid, ann in sorted(live1.items()):
            if tag == "a":
                mv = CF.moves_for(sid, CF.mask_of(ann), CF.answers())
            else:
                lst = [] if tag == "b" else listed
                mv = moves_B(ann, sid, v2, looked, listed)
            if not mv:
                continue
            new, outside, nm = rebuild(ann, mv)
            why = checks(ann, new, outside, nm, mv)
            (OUT / tag / ("held" if why else "ready") / f"{sid}.json").write_text(json.dumps(new, ensure_ascii=False))
            rows.append(dict(id=sid, name=names1[sid], moves={c: [round(v[0], 2), round(v[1], 2)] for c, v in mv.items()},
                             max_move_px=round(max(math.hypot(*v) for v in mv.values()), 1), held=why))
        (OUT / f"build-{tag}.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False))
        mp = np.array([math.hypot(*v) for r in rows for v in r["moves"].values()])
        summary[tag] = dict(sheets=len(rows), ready=sum(not r["held"] for r in rows), held=[(r["name"], r["held"]) for r in rows if r["held"]], corners=len(mp),
                            corner_move_px=dict(median=round(float(np.median(mp)), 2), p90=round(float(np.percentile(mp, 90)), 2), max=round(float(mp.max()), 1)))
    names = names1
    for r in listed:
        r["name"] = names[r["sid"]]
    (OUT / "v2-over-6px-listed.json").write_text(json.dumps(listed, indent=1, ensure_ascii=False))
    summary["v2_over_6px_listed"] = len(listed)
    summary["v2_answered"] = sum(1 for v in v2.values() for r in v.values() if r.get("ok"))
    (OUT / "build-summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False))
    print(json.dumps(summary, indent=1, ensure_ascii=False))


# ---------------------------------------------------------------- scoring
def st(v, nd=1):
    v = np.asarray(list(v), float)
    if not len(v):
        return dict(n=0)
    return dict(n=int(len(v)), median=round(float(np.median(v)), nd), p90=round(float(np.percentile(v, 90)), nd), max=round(float(v.max()), nd))


def cand_set(live, tag):
    """live annotations with the ready candidate files laid over them; also the set of rebuilt sheets."""
    out, rebuilt = dict(live), set()
    for f in (OUT / tag / "ready").glob("*.json"):
        out[f.stem] = json.loads(f.read_text()); rebuilt.add(f.stem)
    return out, rebuilt


_WARPS = {}


def warp_of(tag, sid, ann):
    k = (tag, sid)
    if k not in _WARPS:
        _WARPS[k] = blind().warp(ann)
    return _WARPS[k]


def m_between(a, b):
    """ground metres between two (lon, lat) rows."""
    a, b = np.atleast_2d(a), np.atleast_2d(b)
    return np.hypot((a[:, 0] - b[:, 0]) * 111320 * np.cos(np.radians(a[:, 1])), (a[:, 1] - b[:, 1]) * 110574)


def mask_corners(ann):
    return dict(zip(CORN, cf().mask_of(ann)))


def miss_stats(anns, sids):
    v = [miss(cf().mask_of(anns[s])) for s in sids]
    return dict(px=st(v, 2), m=st([x * 8.5 for x in v], 1))


# ---- ground clicks
def pts_blind561():
    P = json.loads((W / "blind-561/points.json").read_text())["sheets"]
    return {sid: [(p["pixel"], p["modern"][0], p["modern"][1]) for p in v["pairs"]] for sid, v in P.items() if len(v["pairs"]) >= 2}


def pts_hand561():
    seen, hand = set(), {}
    for f, keep in (("hand-points-561-2026-12-04-spread.json", lambda p: p.get("view") == "live"),
                    ("hand-points-561-2026-12-04.json", lambda p: p.get("view") == "live"),
                    ("hand-points-561-2026-12-05-round2.json", lambda p: p.get("round") == 2)):
        for sid, v in json.loads((W / f).read_text()).items():
            for p in v["pairs"]:
                k = (sid, tuple(p.get("pixel", ())))
                if "pixel" in p and keep(p) and k not in seen:
                    seen.add(k); hand.setdefault(sid, []).append((p["pixel"], p["modern"][0], p["modern"][1]))
    return hand


def pts_osm(rnd):
    suf = "" if rnd == 1 else "-r2"
    it = json.loads((W / f"osm-check-561{suf}-items.json").read_text()); ans = json.loads((W / f"osm-check-561{suf}-answers.json").read_text())
    out = {}
    for o in it:
        a = ans.get(str(o["i"]))
        if a and a["status"] == "click":
            out.setdefault(o["sheet"], []).append(([o["x0"] + a["x"], o["y0"] + a["y"]], o["lat"], o["lon"]))
    return out


def pts_first325(name):
    P = json.loads((W / name).read_text())["sheets"]
    return {sid: [(p["pixel"], p["modern"][0], p["modern"][1]) for p in v["pairs"]] for sid, v in P.items() if v["pairs"]}


def ground_score(live, cand, rebuilt, pts, tag):
    """errors (m) of live and candidate at each click, on rebuilt sheets only (pts: sid -> [(pixel, lat, lon)])."""
    a_all, b_all, rows = [], [], []
    for sid, P in pts.items():
        if sid not in rebuilt or sid not in live:
            continue
        px = [p[0] for p in P]; lat = np.array([p[1] for p in P]); lon = np.array([p[2] for p in P])
        ea = m_between(warp_of("live" + tag, sid, live[sid])(px), np.c_[lon, lat])
        eb = m_between(warp_of("cand" + tag, sid, cand[sid])(px), np.c_[lon, lat])
        a_all += list(ea); b_all += list(eb)
        rows.append(dict(sid=sid, n=len(P), live_med=float(np.median(ea)), cand_med=float(np.median(eb))))
    out = dict(sheets=len(rows), points=len(a_all))
    if a_all:
        out["live"], out["cand"] = st(a_all, 1), st(b_all, 1)
        out["median_rise_m"] = round(out["cand"]["median"] - out["live"]["median"], 1)
        out["p90_rise_m"] = round(out["cand"]["p90"] - out["live"]["p90"], 1)
        rise = [(r["cand_med"] - r["live_med"], r["sid"]) for r in rows]
        out["worst_sheet_median_rise_m"] = round(max(x for x, _ in rise), 1)
        out["sheets_median_rise_over_50"] = [s for x, s in rise if x > 50]
        out["point_change_m"] = dict(median=round(float(np.median(np.array(b_all) - np.array(a_all))), 1), max_abs=round(float(np.max(np.abs(np.array(b_all) - np.array(a_all)))), 1))
        out["_arrays"] = (a_all, b_all)
    out["verdict_allowed"] = len(a_all) >= 10
    return out


# ---- 2nd edition blind corner clicks
def corner_clicks(live2, cand2, found):
    res = {}
    names = json.loads(LIVE2.read_text())["sheets"]
    hand_sheets = set()
    ref = json.loads((W / "corners-refined-all-561.json").read_text())
    for sid in found:
        if any(math.dist(found[sid][c], ref[sid][c]["px"]) > 1e-6 for c in CORN):
            hand_sheets.add(sid)
    for rnd, suf in ((1, ""), (2, "-r2")):
        meta = json.loads((W / f"corner-clicks-561{suf}-draw.json").read_text()); ans = json.loads((W / f"corner-clicks-561{suf}-answers.json").read_text())
        d_live, d_cand, d_found, on_hand = [], [], [], 0
        for w in meta["windows"]:
            a = ans.get(str(w["i"]))
            if not a or a["status"] != "click" or w.get("repeat"):
                continue
            sid, c = w["sheet"], w["corner"]
            if sid not in live2:
                continue
            clk = (w["x0"] + a["x"], w["y0"] + a["y"])
            d_live.append(math.dist(clk, mask_corners(live2[sid])[c])); d_cand.append(math.dist(clk, mask_corners(cand2[sid])[c]))
            d_found.append(math.dist(clk, found[sid][c])); on_hand += sid in hand_sheets
        res[f"round{rnd}"] = dict(n=len(d_live), on_hand_corner_sheets=on_hand, live_px=st(d_live, 2), cand_px=st(d_cand, 2), found_px=st(d_found, 2),
                                  median_rise_px=round(float(np.median(d_cand) - np.median(d_live)), 2), p90_rise_px=round(float(np.percentile(d_cand, 90) - np.percentile(d_live, 90)), 2),
                                  note="development set of the refined finder" if rnd == 1 else "fresh sheets for the refined finder")
    return res


# ---- joins
def corner_ground(ann):
    f = ann["items"][0]["body"]["features"]; n = grid_n(ann)
    idx = dict(NW=0, NE=n - 1, SW=n * (n - 1), SE=n * n - 1)
    return {c: tuple(f[i]["geometry"]["coordinates"]) for c, i in idx.items()}


ADJ = {frozenset(x) for x in (("NW", "NE"), ("NE", "SE"), ("SE", "SW"), ("SW", "NW"))}


def join_pairs(live, T, ground=None):
    """corner pairs (sid_a, c_a, sid_b, c_b) on one ground point (within 50 m); ground[(sid, c)] -> (lon, lat) or from the live annotations."""
    if ground is None:
        ground = {(s, c): g for s, a in live.items() for c, g in corner_ground(a).items()}
    keys = [k for k in ground if k in T]
    G = np.array([ground[k] for k in keys])
    mx, my = 111320 * np.cos(np.radians(G[:, 1])), 110574
    pairs = []
    for i in range(len(keys)):
        d = np.hypot((G[i + 1:, 0] - G[i, 0]) * mx[i], (G[i + 1:, 1] - G[i, 1]) * my)
        for j in np.nonzero(d <= 50)[0]:
            k2 = keys[i + 1 + j]
            if k2[0] != keys[i][0]:
                pairs.append((keys[i][0], keys[i][1], k2[0], k2[1]))
    return pairs


def gap(anns, tag, T, sa, ca, sb, cb, ta=None, tb=None):
    pa = np.array(T[(sa, ca)] if ta is None else ta, float)[None]; pb = np.array(T[(sb, cb)] if tb is None else tb, float)[None]
    ga, gb = warp_of(tag, sa, anns[sa])(pa), warp_of(tag, sb, anns[sb])(pb)
    return float(m_between(ga, gb)[0])


def side_pairs(pairs):
    """sheet pairs that share a side: two corner pairs at adjacent corners of both sheets. -> [(sa, ca1, ca2, sb, cb1, cb2)]"""
    by = {}
    for sa, ca, sb, cb in pairs:
        by.setdefault((sa, sb), []).append((ca, cb))
    out = []
    for (sa, sb), L in by.items():
        for i in range(len(L)):
            for j in range(i + 1, len(L)):
                (a1, b1), (a2, b2) = L[i], L[j]
                if a1 != a2 and b1 != b2 and frozenset((a1, a2)) in ADJ and frozenset((b1, b2)) in ADJ:
                    out.append((sa, a1, a2, sb, b1, b2))
    return out


def join_score(live, cand, rebuilt, T, tagname, ground=None):
    pairs = join_pairs(live, T, ground)
    cp = [(p, gap(live, "live" + tagname, T, *p), gap(cand, "cand" + tagname, T, *p)) for p in pairs]
    sp_list = side_pairs(pairs)
    sp = []
    for sa, a1, a2, sb, b1, b2 in sp_list:
        for t in (0.25, 0.5, 0.75):
            ta = np.array(T[(sa, a1)]) + t * (np.array(T[(sa, a2)]) - np.array(T[(sa, a1)]))
            tb = np.array(T[(sb, b1)]) + t * (np.array(T[(sb, b2)]) - np.array(T[(sb, b1)]))
            sp.append(((sa, a1, a2, sb, b1, b2, t), gap(live, "live" + tagname, T, sa, a1, sb, b1, ta, tb), gap(cand, "cand" + tagname, T, sa, a1, sb, b1, ta, tb)))

    def summarize(rows):
        a, b = np.array([r[1] for r in rows]), np.array([r[2] for r in rows])
        worse = b - a
        return dict(n=len(rows), live=st(a), cand=st(b), worse_any=int((worse > 1e-6).sum()), worse_over20=int((worse > 20).sum()),
                    worst_rise_m=round(float(worse.max()), 1), over50_live=int((a > 50).sum()), over50_cand=int((b > 50).sum()))
    out = dict(corner_pairs=summarize(cp), side_points=summarize(sp), side_pairs=len(sp_list))
    out["_worse20"] = [dict(pair=list(r[0]), live=round(r[1], 1), cand=round(r[2], 1)) for r in cp + sp if r[2] - r[1] > 20]
    touched = [r for r in cp if r[0][0] in rebuilt or r[0][2] in rebuilt]
    out["corner_pairs_touching_rebuilt"] = summarize(touched) if touched else dict(n=0)
    return out


def score():
    CF = cf()
    out = {}
    # ======== 2nd edition
    live2, names2 = load_live2()
    found = found2()
    cand2, reb2 = cand_set(live2, "c2")
    sids2 = sorted(live2)
    out["c2"] = dict(sheets=len(live2), rebuilt=len(reb2), kept_live=sorted(names2[s] for s in set(live2) - reb2))
    out["c2"]["fourth_corner_miss_all_sheets"] = dict(live=miss_stats(live2, sids2), cand=miss_stats(cand2, sids2),
                                                      found=dict(px=st([miss(list(found[s][c] for c in CORN)) for s in sids2], 2)))
    out["c2"]["corner_clicks"] = corner_clicks(live2, cand2, found)
    sets = {"blind-561": pts_blind561(), "osm-r1": pts_osm(1), "osm-r2": pts_osm(2), "hand-points (not blind)": pts_hand561()}
    g = {}
    arr = {}
    for nm, P in sets.items():
        r = ground_score(live2, cand2, reb2, P, "2")
        arr[nm] = r.pop("_arrays", ([], []))
        g[nm] = r
    pooled = [x for nm in ("blind-561", "osm-r1", "osm-r2") for x in zip(*arr[nm])]
    if pooled:
        a, b = zip(*pooled)
        g["pooled blind+osm"] = dict(points=len(a), live=st(a), cand=st(b), median_rise_m=round(float(np.median(b) - np.median(a)), 1), p90_rise_m=round(float(np.percentile(b, 90) - np.percentile(a, 90)), 1))
    out["c2"]["ground"] = g
    T2 = {(s, c): tuple(found[s][c]) for s in sids2 for c in CORN}
    ov = json.loads((OUT / "t-override.json").read_text()) if (OUT / "t-override.json").exists() else {}   # round 2 only: corners Tuệ answered (four_corner_round2.py)
    T2.update({tuple(k.split("|")): tuple(v) for k, v in ov.get("2", {}).items()})
    out["c2"]["joins"] = join_score(live2, cand2, reb2, T2, "2")
    g2 = {(s_, c): g for s_, a in live2.items() for c, g in corner_ground(a).items()}
    out["c2"]["control_ground_disagreement_at_shared_corners_m"] = st([float(m_between(np.array([g2[(p[0], p[1])]]), np.array([g2[(p[2], p[3])]]))[0]) for p in join_pairs(live2, T2)])
    cand2c, reb2c = cand_set(live2, "c2dec")
    if (OUT / "c2dec").exists():
      out["c2_sensitivity_decimal_pixels"] = dict(joins=join_score(live2, cand2c, reb2c, T2, "2c"), ground={nm: {k: v for k, v in ground_score(live2, cand2c, reb2c, P, "2c").items() if k != "_arrays"} for nm, P in sets.items()})
    # ======== 1st edition
    live1, names1 = load_live1()
    S = CF.tstate()
    T1 = {k: v["T"] for k, v in S.items()}
    ground1 = {k: tuple(v["ground"]) for k, v in S.items() if v["ground"]}
    v2 = json.loads((OUT / "v2-all.json").read_text())
    looked = looked_1st(); ans = CF.answers()
    T2b = {}
    for k, v in S.items():
        r = (v2.get(k[0]) or {}).get(k[1])
        T2b[k] = tuple(r["xy"]) if (k not in looked and r and r.get("ok")) else v["T"]
    T1.update({tuple(k.split("|")): tuple(v) for k, v in ov.get("1", {}).items()}); T2b.update({tuple(k.split("|")): tuple(v) for k, v in ov.get("1", {}).items()})
    sids1 = sorted(live1)
    pts1 = {"first-325 (7 Dec ground check)": pts_first325("first-325/points.json"), "grid-test-325 (blind)": pts_first325("grid-test-325/points.json")}
    for tag in ("a", "b"):
        cand1, reb1 = cand_set(live1, tag)
        o = dict(sheets=len(live1), rebuilt=len(reb1))
        o["fourth_corner_miss_all_sheets"] = dict(live=miss_stats(live1, sids1), cand=miss_stats(cand1, sids1))
        o["fourth_corner_miss_rebuilt_sheets"] = dict(live=miss_stats(live1, sorted(reb1)), cand=miss_stats(cand1, sorted(reb1)))
        g, arr = {}, {}
        for nm, P in pts1.items():
            r = ground_score(live1, cand1, reb1, P, "1" + tag)
            arr[nm] = r.pop("_arrays", ([], []))
            g[nm] = r
        pooled = [x for nm in arr for x in zip(*arr[nm])]
        if pooled:
            a, b = zip(*pooled)
            g["pooled both sets"] = dict(points=len(a), live=st(a), cand=st(b), median_rise_m=round(float(np.median(b) - np.median(a)), 1), p90_rise_m=round(float(np.percentile(b, 90) - np.percentile(a, 90)), 1))
        o["ground"] = g
        gg = {k: tuple(v["ground"]) for k, v in S.items() if v["ground"]}
        o["control_ground_disagreement_at_shared_corners_m"] = st([float(m_between(np.array([tuple(S[(p[0], p[1])]["ground"])]), np.array([tuple(S[(p[2], p[3])]["ground"])]))[0]) for p in join_pairs(live1, T1, ground1)])
        o["joins_T1_tue_else_side_finder"] = join_score(live1, cand1, reb1, T1, "1" + tag, ground1)
        if tag == "b":
            o["joins_T2_tue_else_v2"] = join_score(live1, cand1, reb1, T2b, "1" + tag + "T2", ground1)
        out["first_" + tag] = o
    # (e) B against A on the same points: the sheets A rebuilt (points there are moved by A and by B)
    candA, rebA = cand_set(live1, "a"); candB, _ = cand_set(live1, "b")
    ea = {}
    for nm, P in pts1.items():
        la, ca_, cb_ = [], [], []
        for sid, Q in P.items():
            if sid not in rebA:
                continue
            px = [q[0] for q in Q]; ll = np.c_[[q[2] for q in Q], [q[1] for q in Q]]
            la += list(m_between(warp_of("live1a", sid, live1[sid])(px), ll)); ca_ += list(m_between(warp_of("cand1a", sid, candA[sid])(px), ll)); cb_ += list(m_between(warp_of("cand1b", sid, candB[sid])(px), ll))
        ea[nm] = dict(points=len(la), live=st(la), A=st(ca_), B=st(cb_), B_minus_A_median=round(float(np.median(cb_) - np.median(ca_)), 1), B_minus_A_p90=round(float(np.percentile(cb_, 90) - np.percentile(ca_, 90)), 1))
    out["first_b"]["b_vs_a_on_the_sheets_a_rebuilt"] = ea
    # earlier first-order gap on candidate A, to reproduce the recorded 32.6 / 112.7 -> 18.5 / 43.9
    import io, contextlib
    if not ov:    # the first-order rerun belongs to round 1 (candidate A as built there)
        CF.OUT = OUT / "scratch-cf"; CF.OUT.mkdir(exist_ok=True)
        with contextlib.redirect_stdout(io.StringIO()):
            CF.join()
        j = json.loads((CF.OUT / "join.json").read_text())["summary"]
        out["first_a"]["earlier_first_order_join_rerun"] = dict(all_before=j["all_before"], all_after=j["all_after"], worse_over20=j["worse_over20"], sheet_pairs_before=j["sheet_pairs_before"], sheet_pairs_after=j["sheet_pairs_after"])
    (OUT / "score.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps(out, indent=1, ensure_ascii=False))


def ledger_2nd():
    """claim-ledger rows 'Published, on hand points' and 'Blind test', rerun with the live annotation and with C2 as 'published' (blind_561's own code)."""
    import io, contextlib, re
    B = blind()
    live2, _ = load_live2()
    cand2, _ = cand_set(live2, "c2")
    res = {}
    for nm, anns in (("live", live2), ("c2", cand2)):
        B.published = lambda sid, anns=anns: anns[sid]
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            B.score()
        txt = buf.getvalue()
        res[nm] = dict(blind_lines=[l for l in txt.splitlines() if l[:2] in ("1 ", "2 ", "3 ") or l.startswith("VERDICT") or l.startswith("scored sheets")])
        # hand points, as check_score
        seen, hand = set(), {}
        for f, keep in (("hand-points-561-2026-12-04-spread.json", lambda p: p.get("view") == "live"),
                        ("hand-points-561-2026-12-04.json", lambda p: p.get("view") == "live"),
                        ("hand-points-561-2026-12-05-round2.json", lambda p: p.get("round") == 2)):
            for sid, v in json.loads((W / f).read_text()).items():
                for p in v["pairs"]:
                    k = (sid, tuple(p.get("pixel", ())))
                    if "pixel" in p and keep(p) and k not in seen:
                        seen.add(k); hand.setdefault(sid, []).append(p)
        before = B.old()
        new, now29, was, closer = [], [], [], 0
        for sid, pairs in hand.items():
            a, b_ = B.misses(sid, pairs, before)
            new += list(a)
            if b_ is not None:
                was += list(b_); now29 += list(a); closer += int(np.median(a) < np.median(b_))
        res[nm]["hand_points"] = dict(sheets=len(hand), points=len(new), median_m=round(float(np.median(new))), on_site_points=len(was), on_site_before_m=round(float(np.median(was))),
                                      on_site_now_m=round(float(np.median(now29))), closer=closer)
    (OUT / "ledger-2nd.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"v2run": v2run, "build": build, "score": score, "ledger2": ledger_2nd}[sys.argv[1]]()
