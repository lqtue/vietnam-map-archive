"""Apply the frozen refined corner finder (refine_corner_561.py) to all 348 second-edition sheets and rebuild the
trial placement with those corners. Rule: docs/research/terrain-coast-561.md ('Refined corners for all 348').
Run from the main checkout root with the system python3 (it has pyproj):  python3 <this> fetch | refine | trial | carry <previous trial file>
fetch: corner windows from the R2 tile host only. refine: -> corners-refined-all-561.json.
trial: -> grid-trial-561-refined.json and corners-all-check-561.json. The sheet JSONs and grid-trial-561.json are not edited."""
import json, math, os, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve(); sys.path[:0] = [str(HERE.parent), str(HERE.parents[2] / "work/core")]
import grid_trial_561 as R
import refine_corner_561 as F
W = R.W; REF = W / "corners-refined-all-561.json"
IDS = [r["sheet"] for r in R.TABLE]
C4 = ("NW", "NE", "SE", "SW")

def fetch():
    os.environ["VMA_TILES_R2"] = "1"
    from vma_core import iiif as V
    count = [0]; get = V._vma_get
    def only_r2(u, *a, **k):
        assert u.startswith("https://tiles.maparchive.vn/"), u; count[0] += 1; return get(u, *a, **k)
    V._vma_get = only_r2
    info, seen = V.get_image_info, {}                       # one info.json request per sheet
    V.get_image_info = lambda b, *a, **k: seen[b] if b in seen else seen.setdefault(b, info(b, *a, **k))
    draw = F.WIN.parent / "corner-refine-561-all-draw.json"
    draw.write_text(json.dumps({"sheet_json_sha256": {s: "" for s in IDS}}))
    try: F.fetch([draw])
    finally: print("requests", count[0], flush=True)

def refine():
    out = {}
    for sid in IDS:
        out[sid] = {c: F.refine_one(sid, c) if (F.WIN / f"{sid}_{c}.png").exists() else (F.stored(sid)[c], "no window: stored") for c in C4}
    lost = sum(o[1] == "no window: stored" for d in out.values() for o in d.values())
    assert lost <= 14, f"{lost} corners have no window (over 1%): run fetch again"
    frozen = json.loads(F.OUT.read_text())                  # the 20 sheets of corner round 2: the finder must reproduce them
    gap = max(math.hypot(*np.subtract(out[s][c][0], frozen[s][c])) for s in frozen for c in C4)
    print("round-2 sheets reproduced to", round(gap, 4), "px over", len(frozen), "sheets;",
          "corners without a window:", lost)
    assert gap < 0.01, "not the frozen finder's corners"
    REF.write_text(json.dumps({s: {c: {"px": [round(float(v), 2) for v in o[0]], "why": o[1]} for c, o in d.items()} for s, d in out.items()}))
    print(len(out), "sheets ->", REF)

def sides(q):
    p = {c: np.array(q[c], float) for c in C4}
    return np.array([np.linalg.norm(p["NE"] - p["NW"]), np.linalg.norm(p["SE"] - p["SW"]), np.linalg.norm(p["SW"] - p["NW"]), np.linalg.norm(p["SE"] - p["NE"])])

def standard_medians(corners):
    """median width, height (px) of the sheets within 2.5% of a 37.5 x 50 km frame at the old scale"""
    v = np.array([[(s[0] + s[1]) / 2, (s[2] + s[3]) / 2] for s in (sides(corners[i]) for i in IDS)])
    ok = (abs(v[:, 0] * R.G.SX / 37500 - 1) <= .025) & (abs(v[:, 1] * R.G.SY / 50000 - 1) <= .025)
    return np.median(v[ok], axis=0), int(ok.sum())

def trial():
    stored = {s: R.G.sheet(s)["corners"] for s in IDS}
    ref = json.loads(REF.read_text())
    new = {s: {c: ref[s][c]["px"] for c in C4} for s in IDS}
    (w0, h0), n0 = standard_medians(stored); (w1, h1), n1 = standard_medians(new)
    old_trial = {s["sheet"]: s for s in json.loads((W / "grid-trial-561.json").read_text())["sheets"]}
    # check 1: side lengths over the standard sheets of the trial
    std = [s for s in IDS if old_trial[s]["rule"] == "standard cell"]
    def off(corners, s):
        a = sides(corners[s]); mw, mh = np.median([[sides(corners[i])[:2].mean(), sides(corners[i])[2:].mean()] for i in std], axis=0)
        return np.abs(a - [mw, mw, mh, mh])
    def count(corners, px):
        v = np.array([[sides(corners[s])[:2].mean(), sides(corners[s])[2:].mean()] for s in std]); d = np.abs(v - np.median(v, axis=0))
        return int((d >= px).any(axis=1).sum())
    check1 = {"standard_sheets": len(std), "off_12px": [count(stored, 12), count(new, 12)], "off_20px": [count(stored, 20), count(new, 20)],
              "median_abs_dev_px": [round(float(np.median(off_all)), 2) for off_all in (
                  np.concatenate([off(stored, s) for s in std]), np.concatenate([off(new, s) for s in std]))]}
    # hand points before (the first trial) and after
    def misses():
        out = []
        for sid, pairs in R.hand_points().items():
            f = R.placement(sid, next(r["name"] for r in R.TABLE if r["sheet"] == sid))[0]
            pred = f(np.array([p["pixel"] for p in pairs], float)); m = np.array([p["modern"] for p in pairs])
            out.append(np.hypot((m[:, 1] - pred[:, 0]) * 111320 * np.cos(np.radians(m[:, 0])), (m[:, 0] - pred[:, 1]) * 110574))
        return np.concatenate(out)
    before = misses()
    # from here every placement uses the refined corners and the re-derived scale
    R.use_corners(new, w0, h0, w1, h1)
    after = misses()
    check2 = {"points": int(len(after)), "median_miss_m": [round(float(np.median(before))), round(float(np.median(after)))],
              "p75_miss_m": [round(float(np.percentile(before, 75))), round(float(np.percentile(after, 75)))]}
    sheets, moved, worse = [], [], []
    for r in R.TABLE:
        sid, name = r["sheet"], r["name"]
        f, rect, why, _ = R.placement(sid, name)
        gap, nine, ll = R.warp_gap(f, new[sid])
        sheets.append({"sheet": sid, "corners": new[sid], "name": name, "rule": why, "provisional": why == "long frame: side from the stored record",
                       "rect_km": [round(float(v), 2) for v in rect], "frame_km": [round(float(v), 2) for v in R.frame(sid, name, rect)],
                       "transformation": {"type": "polynomial", "options": {"order": 2}},
                       "gcps": [{"pixel": [round(float(v)) for v in px], "lonlat": [round(float(a), 6) for a in p]} for px, p in zip(nine, ll)],
                       "warp_gap_m": round(gap, 1)})
        step = {c: float(np.hypot(*(np.subtract(new[sid][c], stored[sid][c])))) for c in C4}
        if max(step.values()) > 12: moved.append({"sheet": sid, "name": name, "worst_px": round(max(step.values()), 1), "corners": [c for c in C4 if step[c] > 12]})
        if sid in std and (off(new, sid) - off(stored, sid)).max() >= 12: worse.append(name)
    adopt = (check1["off_12px"][1] < check1["off_12px"][0] and check1["off_20px"][1] < check1["off_20px"][0]
             and check2["median_miss_m"][1] <= check2["median_miss_m"][0] + 10)
    shift = list(R.SHIFT)
    (W / "grid-trial-561-refined.json").write_text(json.dumps({"shift_m": shift, "corners": "refined", "scale_median_px": [[float(w0), float(h0)], [float(w1), float(h1)]],
                                                               "sheets": sheets}, ensure_ascii=False, indent=1))
    rep = {"adopt": bool(adopt), "standard_medians_px": {"stored": [round(float(w0), 1), round(float(h0), 1), n0], "refined": [round(float(w1), 1), round(float(h1), 1), n1]},
           "check1_sides": check1, "check2_hand_points": check2, "moved_over_12px": sorted(moved, key=lambda m: -m["worst_px"]), "sides_got_worse": worse}
    (W / "corners-all-check-561.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1))
    print(json.dumps({k: v for k, v in rep.items() if k != "moved_over_12px"}, ensure_ascii=False))
    print("sheets with a corner moved over 12 px:", len(moved), [(m["name"], m["worst_px"]) for m in rep["moved_over_12px"][:12]])

def carry():
    """carry <previous trial file>: re-key today's marks from that trial to the one served now. A sheet with a corner
    moved over 12 px, or a changed frame, goes back unmarked. The marks file is copied first, never read from a copy."""
    import hashlib, time
    import serve_trial_561 as S
    raw = Path(sys.argv[2]).read_bytes(); old = hashlib.sha256(raw).hexdigest()[:12]
    assert old != S.SHA, "that is the trial being served"
    P = {t["sheet"]: t for t in json.loads(raw)["sheets"]}
    def moved(sid):
        was = P[sid].get("corners") or R.G.sheet(sid)["corners"]
        step = max(math.hypot(*np.subtract(S.SHEETS[sid]["corners"][c], was[c])) for c in C4)
        ground = max((math.hypot((a["lonlat"][0] - b["lonlat"][0]) * 111320 * math.cos(math.radians(a["lonlat"][1])),
                                 (a["lonlat"][1] - b["lonlat"][1]) * 110574)
                      for a, b in zip(S.SHEETS[sid]["gcps"], P[sid]["gcps"])), default=0)      # a changed shift moves only these
        return step > 12 or ground > 50 or max(abs(np.subtract(S.SHEETS[sid]["frame_km"], P[sid]["frame_km"]))) > 0.05
    M = json.loads(S.MARKS.read_text()); carried, dropped = 0, []
    S.MARKS.with_name(f"trial-check-561.{time.strftime('%Y%m%d-%H%M%S')}.json").write_text(json.dumps(M, indent=1))
    for sid, m in M.items():
        if m["trial_sha"] != old: continue
        if moved(sid): dropped.append(S.SHEETS[sid]["name"]); continue
        m.update(trial_sha=S.SHA, carried_from=old); carried += 1
    S.MARKS.write_text(json.dumps(M, indent=1))
    print("marks carried", carried, "| to look at again:", dropped)

if __name__ == "__main__":
    {"fetch": fetch, "refine": refine, "trial": trial, "carry": carry}[sys.argv[1]]()
