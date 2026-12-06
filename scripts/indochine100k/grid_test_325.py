#!/usr/bin/env python3
"""1st edition (series 325): blind ground test of the km-grid placement. Rule: docs/research/grid-test-325.md.
Page, click store and repeat check are blind_561's (as first_325 uses them). Nothing is written to the site.

    python3 grid_test_325.py draw     # once, after the re-click rebuild of grid-place.json; copies the pictures (no network)
    python3 grid_test_325.py serve    # click page, http://127.0.0.1:8806
    python3 grid_test_325.py score"""
import hashlib, json, random, shutil, statistics as st, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
import blind_561 as B

ROOT = HERE.parents[2] / "work/indochine-100k"
SRC = ROOT / "place-61-325"
W = ROOT / "grid-test-325"
SHIFT = (480.0, -26.0)
SEED, N, PORT = "325:grid-test", 20, 8806


def grid():
    return json.loads((SRC / "grid-place.json").read_text())


def annotation(r):
    """Unshifted grid placement as a first-order annotation (what blind_561.warp reads)."""
    pts = " ".join(f"{round(g['px'][0])},{round(g['px'][1])}" for g in r["gcps"])
    return {"items": [{"target": {"selector": {"type": "SvgSelector", "value": f'<svg><polygon points="{pts}" /></svg>'}},
                       "body": {"transformation": {"type": "polynomial", "options": {"order": 1}},
                                "features": [{"properties": {"resourceCoords": g["px"]},
                                              "geometry": {"coordinates": g["lonlat"]}} for g in r["gcps"]]}}]}


def adapt():
    rows = {r["id"]: r for r in grid()["rows"]}
    B.OUT, B.PICS, B.POINTS, B.PORT, B.SPARE = W, W / "pictures", W / "points.json", PORT, 0
    B.published = lambda sid: annotation(rows[sid])
    B.sheet_names = lambda: {s: r["name"] for s, r in rows.items()}
    B.sheet_sizes = lambda: {s: json.loads((SRC / "pictures" / f"{s}.size").read_text()) for s in rows}
    B.sheet_base = lambda sid: None
    return rows


def draw():
    out = W / "draw.json"
    assert not out.exists(), "the draw is made once"
    G = grid()
    bad = [r["name"] for r in G["rows"] if r["dropped"] and r["name"] in ("Muong - May (W)", "Cap Pak - Loung")]
    assert not bad, f"re-click first: {bad}"
    sha = hashlib.sha256((SRC / "grid-place.json").read_bytes()).hexdigest()[:12]
    eligible = sorted(r["id"] for r in G["rows"] if r["grade_fit_status"].startswith("pass"))
    order = random.Random(SEED).sample(eligible, len(eligible))
    names = {r["id"]: r["name"] for r in G["rows"]}
    W.mkdir(exist_ok=True)
    (W / "pictures").mkdir(exist_ok=True)
    for s in order:                      # half-size pictures already on disk from the placement work
        shutil.copy(SRC / "pictures" / f"{s}.jpg", W / "pictures" / f"{s}.jpg")
    out.write_text(json.dumps({"seed": SEED, "grid_place_sha": sha, "eligible": len(eligible),
                               "sheets": [{"sheet": s, "name": names[s]} for s in order[:N]], "reserve": order[N:]},
                              indent=1, ensure_ascii=False))
    print(f"eligible {len(eligible)}; sha {sha}")
    for i, s in enumerate(order[:N], 1):
        print(f"{i:2d} {names[s]}")


def serve():
    adapt()
    B.serve()


def score():
    adapt()
    d = json.loads((W / "draw.json").read_text())
    assert hashlib.sha256((SRC / "grid-place.json").read_bytes()).hexdigest()[:12] == d["grid_place_sha"], "placement changed"
    P = B.load_points()
    sheets = []
    for sid in B.queue(P):
        v = P["sheets"].get(sid)
        if not v or len(v["pairs"]) < 2:
            continue
        lat, lon = np.array([p["modern"] for p in v["pairs"]], float).T
        at = B.warp(B.published(sid))([p["pixel"] for p in v["pairs"]])
        e = (lon - at[:, 0]) * 111320 * np.cos(np.radians(lat))
        n = (lat - at[:, 1]) * 110574
        un, ca = np.hypot(e, n), np.hypot(e - SHIFT[0], n - SHIFT[1])
        sheets.append({"id": sid, "name": v["name"], "points": len(ca), "candidate_m": float(np.median(ca)),
                       "unshifted_m": float(np.median(un)), "e": list(map(float, e)), "n": list(map(float, n))})
    left = [v["name"] for v in P["sheets"].values() if v.get("done") and len(v["pairs"]) < 2]
    k = len(sheets)
    out = {"scored_sheets": k, "left": left}
    if k:
        c = np.array([s["candidate_m"] for s in sheets])
        rng = np.random.default_rng(int(hashlib.sha256(SEED.encode()).hexdigest()[:8], 16))
        boot = [np.median(rng.choice(c, k)) for _ in range(10000)]
        lo, hi = np.percentile(boot, [2.5, 97.5])
        over = int((c > 600).sum())
        closer = sum(s["candidate_m"] < s["unshifted_m"] for s in sheets)
        p1 = bool(np.median(c) <= 300 and hi <= 400)
        p2 = over <= 0.2 * k
        p3 = closer >= 0.75 * k
        out.update(median_candidate_m=round(float(np.median(c))), interval_m=[round(lo), round(hi)],
                   median_unshifted_m=round(float(np.median([s["unshifted_m"] for s in sheets]))),
                   over_600=over, candidate_closer_on=closer, parts=dict(typical=p1, bad_sheets=p2, shift=p3),
                   quote_with=f"counting {len(left)} left sheets as bad: {over + len(left)} of {k + len(left)} over 600 m",
                   best_median_shift_m=[round(st.median(x for s in sheets for x in s["e"])), round(st.median(x for s in sheets for x in s["n"]))])
        out["verdict"] = "no verdict: fewer than 16 sheets" if k < 16 else "pass" if (p1 and p2 and p3) else "fail"
    if P.get("repeat_done"):
        rep = [float(B.metres(np.array([P["sheets"][s]["pairs"][i]["modern"][::-1]]), *r["modern"])[0])
               for r in P["repeat_done"] for s, i in [r["of"]]]
        out["reader_repeat_m"] = {"points": len(rep), "median": round(st.median(rep)), "worst": round(max(rep))}
    out["sheets"] = [{kk: (round(v) if isinstance(v, float) else v) for kk, v in s.items() if kk not in ("e", "n")} for s in sheets]
    (W / "score.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps({kk: v for kk, v in out.items() if kk != "sheets"}, ensure_ascii=False))


if __name__ == "__main__":
    {"draw": draw, "serve": serve, "score": score}[sys.argv[1]]()
