"""Series 561: hand-click the corners of the sheets where the corner finder cannot be trusted (a fix, not a test).
Rule: docs/research/terrain-coast-561.md ('Hand corners'). Run from the main checkout root with the system python3:
  python3 <this> make          -> corner-fix-561-draw.json (worktree) and corner-fix-561/crops/ (main checkout)
  python3 <this> page [port]   -> the blind click page of corner_clicks_561.py on these crops (default 8801)
  python3 <this> score         -> corners-hand-561.json (refined corners, these sheets replaced) + corner-fix-561-score.json
  python3 <this> make2         -> round two: the corners not found, plus two clicks one line off
  python3 <this> page2 [port]  -> the same page for round two, with its own answers file
Sheets: corner-shape-561.json 'to_click'. Windows are 480 px; their centre is moved off the expected corner (the
trial's frame mapped back to pixels) by a random jitter, and the browser gets no sheet name and no machine corner."""
import json, math, os, random, sys
from http.server import ThreadingHTTPServer
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve(); sys.path[:0] = [str(HERE.parent), str(HERE.parents[2] / "work/core")]
import corner_clicks_561 as C
W = HERE.parents[2] / "work/indochine-100k"; M = Path("work/indochine-100k")
C.DRAW = W / "corner-fix-561-draw.json"; C.ANSWERS = W / "corner-fix-561-answers.json"; C.CROPS = M / "corner-fix-561/crops"
SCORE = W / "corner-fix-561-score.json"; HAND = W / "corners-hand-561.json"
C4 = ("NW", "NE", "SE", "SW"); S, SEED, JIT, REPEATS = 480, 20261208, 100, 10

DRAW2 = W / "corner-fix2-561-draw.json"; ANSWERS2 = W / "corner-fix2-561-answers.json"; CROPS2 = M / "corner-fix2-561/crops"
ONE_LINE_OFF = (30, 115)                   # round-one windows clicked on the next line over (pictures 31 and 116)
OPPOSITE = {"NW": "SE", "SE": "NW", "NE": "SW", "SW": "NE"}

def make2():
    if DRAW2.exists(): sys.exit(f"{DRAW2.name} exists; the draw is made once")
    meta = json.loads(C.DRAW.read_text()); ans = json.loads(C.ANSWERS.read_text())
    win = [w for w in meta["windows"] if not w.get("repeat") and (ans[str(w["i"])]["status"] != "click" or w["i"] in ONE_LINE_OFF)]
    random.Random(SEED + 1).shuffle(win)
    win = [{**w, "was": w["i"], "i": i} for i, w in enumerate(win)]
    CROPS2.mkdir(parents=True, exist_ok=True)
    for w in win: (CROPS2 / f"{w['i']}.png").write_bytes((C.CROPS / f"{w['was']}.png").read_bytes())
    DRAW2.write_text(json.dumps({"size": S, "windows": win}, indent=1))
    print(len(win), "windows")

def trial_sheets():
    return {s["name"]: s for s in json.loads((W / "grid-trial-561.json").read_text())["sheets"]}

def expected(R, s):
    """the printed frame's corners in scan pixels, by the mapping that placed the sheet in the first trial"""
    A, _, _ = R.G.mapping(s["sheet"], R.placement(s["sheet"], s["name"])[1])
    x0, x1, y0, y1 = [v * 1000 for v in s["frame_km"]]
    return dict(zip(C4, (np.array([[x0, y1], [x1, y1], [x1, y0], [x0, y0]]) - A[2]) @ np.linalg.inv(A[:2])))

def make():
    if C.DRAW.exists(): sys.exit(f"{C.DRAW.name} exists; the draw is made once")
    from PIL import Image
    import grid_trial_561 as R
    os.environ["VMA_TILES_R2"] = "1"
    from vma_core import iiif as V
    count = [0]; get = V._vma_get
    def only_r2(u, *a, **k):
        assert u.startswith("https://tiles.maparchive.vn/"), u; count[0] += 1; return get(u, *a, **k)
    V._vma_get = only_r2
    rng = random.Random(SEED); T = trial_sheets()
    todo = json.loads((W / "corner-shape-561.json").read_text())["to_click"]
    win = [{"sheet": T[n]["sheet"], "corner": c, "expected": [float(v) for v in e]} for n in todo for c, e in expected(R, T[n]).items()]
    win += [{**w, "repeat": True} for w in rng.sample(win, REPEATS)]
    rng.shuffle(win)
    C.CROPS.mkdir(parents=True, exist_ok=True)
    fetched = 0
    for i, w in enumerate(win):
        sid, c = w["sheet"], w["corner"]; ex, ey = w.pop("expected"); w["i"] = i
        stored = json.loads((M / f"{sid}.json").read_text())["corners"][c]
        wx, wy = json.loads((M / "corner-refine-561" / f"{sid}_{c}.json").read_text())
        if max(abs(ex - stored[0]), abs(ey - stored[1])) <= 60:      # cut from the 600 px window already on disk
            pick = lambda e, o: rng.randint(max(o, round(e) - S // 2 - JIT), min(o + 600 - S, round(e) - S // 2 + JIT))
            w["x0"], w["y0"] = pick(ex, wx), pick(ey, wy)
            im = Image.open(M / "corner-refine-561" / f"{sid}_{c}.png").crop((w["x0"] - wx, w["y0"] - wy, w["x0"] - wx + S, w["y0"] - wy + S))
        else:                                                         # the frame is far from the stored corner: fetch
            url = "https://iiif.maparchive.vn/iiif/" + sid
            info = V.get_image_info(url)
            w["x0"] = min(max(0, round(ex) - S // 2 + rng.randint(-JIT, JIT)), info["width"] - S)
            w["y0"] = min(max(0, round(ey) - S // 2 + rng.randint(-JIT, JIT)), info["height"] - S)
            st = {}
            im = V.fetch_crop_level0(url, w["x0"], w["y0"], S, S, S, stats=st, max_workers=6)
            assert st.get("coverage", 0) >= 1, (sid, c, st)
            fetched += 1
        im.convert("RGB").save(C.CROPS / f"{i}.png")
    C.DRAW.write_text(json.dumps({"seed": SEED, "size": S, "sheets": todo, "windows": win}, indent=1))
    print(len(todo), "sheets,", len(win), "windows;", fetched, "fetched with", count[0], "requests to the tiles host")

def score():
    import grid_trial_561 as R
    import corners_all_561 as A
    meta = json.loads(C.DRAW.read_text()); ans = json.loads(C.ANSWERS.read_text())
    ref = {s: {c: v[c]["px"] for c in C4} for s, v in json.loads((W / "corners-refined-all-561.json").read_text()).items()}
    final = {s: dict(q) for s, q in ref.items()}
    first, rep, unfound = {}, {}, []
    for w in meta["windows"]:
        a = ans.get(str(w["i"]))
        if not a: sys.exit(f"window {w['i']} not answered")
        key = (w["sheet"], w["corner"])
        if a["status"] != "click":
            if not w.get("repeat"): unfound.append(key)
            continue
        (rep if w.get("repeat") else first)[key] = [round(w["x0"] + a["x"], 2), round(w["y0"] + a["y"], 2)]
    if DRAW2.exists():                      # a round-two answer replaces the round-one answer for that corner
        ans2 = json.loads(ANSWERS2.read_text())
        for w in json.loads(DRAW2.read_text())["windows"]:
            a = ans2.get(str(w["i"]))
            if not a: sys.exit(f"round two window {w['i']} not answered")
            key = (w["sheet"], w["corner"])
            first.pop(key, None)
            if key in unfound: unfound.remove(key)
            if a["status"] == "click": first[key] = [round(w["x0"] + a["x"], 2), round(w["y0"] + a["y"], 2)]
            else: unfound.append(key)
    T = trial_sheets(); name = {t["sheet"]: n for n, t in T.items()}
    hand, filled, kept = {T[n]["sheet"] for n in meta["sheets"]}, [], []
    for sid in sorted(hand):
        missing = [c for c in C4 if (sid, c) not in first]
        if len(missing) > 1: hand.discard(sid); kept.append(name[sid]); continue
        for c in C4:
            if c not in missing: final[sid][c] = first[sid, c]
        for c in missing:                   # one corner short: complete the parallelogram, never the refined value
            a, b = [k for k in C4 if k not in (c, OPPOSITE[c])]
            final[sid][c] = [round(float(v), 2) for v in np.subtract(np.add(first[sid, a], first[sid, b]), first[sid, OPPOSITE[c]])]
            filled.append([name[sid], c])
    skew = lambda q: float(np.linalg.norm(np.add(q["NW"], q["SE"]) - np.add(q["NE"], q["SW"])))
    outside = {n: round(skew(final[T[n]["sheet"]]), 1) for n in meta["sheets"] if skew(final[T[n]["sheet"]]) > 13.8}
    def misses(per=None):
        out = []
        for sid, pairs in R.hand_points().items():
            f = R.placement(sid, name[sid])[0]
            pred = f(np.array([p["pixel"] for p in pairs], float)); m = np.array([p["modern"] for p in pairs])
            out.append(np.hypot((m[:, 1] - pred[:, 0]) * 111320 * np.cos(np.radians(m[:, 0])), (m[:, 0] - pred[:, 1]) * 110574))
            if per is not None and name[sid] in meta["sheets"]: per.setdefault(name[sid], []).append(round(float(np.median(out[-1]))))
        return float(np.median(np.concatenate(out)))
    stored = {s: R.G.sheet(s)["corners"] for s in A.IDS}
    (w0, h0), _ = A.standard_medians(stored); (w1, h1), _ = A.standard_medians(ref); (w2, h2), _ = A.standard_medians(final)
    per = {}
    R.use_corners(ref, w0, h0, w1, h1); before = misses(per)
    R.use_corners(final, w1, h1, w2, h2)
    onframe = {sid for sid in hand if name[sid] in R.CORNER_ERROR}
    base = R.rectangle                       # hand corners are on the map, so fit them to the printed frame, not the margin
    R.rectangle = lambda sid, n: (R.frame(sid, n, base(sid, n)[0]), "hand corners on the printed frame") if sid in onframe else base(sid, n)
    after = misses(per)
    pk = T["Pa-Kha (W)"]
    q = expected(R, pk)
    out = {"clicked": len(first), "unfound": [[name[s], c] for s, c in unfound],
           "filled_as_parallelogram": filled, "sheets_left_on_refined_corners": kept, "sheet_misses_m_before_after": per,
           "noise_px": [round(math.dist(rep[k], first[k]), 1) for k in rep if k in first],
           "check1_skew_over_13_8px": outside, "check2_hand_median_m": [round(before), round(after)],
           "check3_pakha_east_x": [round(float(q["NE"][0])), round(float(q["SE"][0]))],
           "fitted_to_printed_frame": sorted(name[s] for s in onframe)}
    HAND.write_text(json.dumps(final))
    SCORE.write_text(json.dumps(out, ensure_ascii=False, indent=1)); print(json.dumps(out, ensure_ascii=False))

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "page2":
        C.DRAW, C.ANSWERS, C.CROPS = DRAW2, ANSWERS2, CROPS2
        old = ("<span>Click the corner of the <b>thin inner frame line</b> (the line the tick marks stand on), "
               "not the thick outer border.</span>")
        assert old in C.PAGE
        C.PAGE = C.PAGE.replace(old, "<span><b>Click the corner of the small km-number box that points into the map</b> "
                                     "(blank paper is fine). No box: where the two thin lines meet.</span>")
        cmd = "page"
    if cmd == "page":
        port = int(sys.argv[2]) if len(sys.argv) > 2 else 8801
        print(f"http://localhost:{port}", flush=True); ThreadingHTTPServer(("127.0.0.1", port), C.H).serve_forever()
    else:
        {"make": make, "make2": make2, "score": score}[cmd]()
