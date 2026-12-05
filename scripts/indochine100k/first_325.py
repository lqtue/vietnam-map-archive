#!/usr/bin/env python3
"""1st edition (series 325): ground check of the live placement against a shifted candidate.
Rule: docs/research/first-edition-325.md, written before any point was clicked. Nothing is written to the site.

    python3 <wt>/scripts/indochine100k/first_325.py prep    # twins, suspects, the random sample (no network)
    python3 <wt>/scripts/indochine100k/first_325.py setup   # draw.json: the 20 and the reserve order (no network)
    VMA_TILES_R2=1 python3 <wt>/scripts/indochine100k/first_325.py fetch [SPARES]   # pictures from tiles.maparchive.vn
    python3 <wt>/scripts/indochine100k/first_325.py serve   # click page, http://127.0.0.1:8802
    python3 <wt>/scripts/indochine100k/first_325.py score
Run from the main checkout root, after first_325_live.mjs."""
import json, math, random, statistics as st, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
import blind_561 as B                                  # the page, picture fetch and click store of the 2nd-edition blind test
W = HERE.parents[2] / "work/indochine-100k/first-325"
SHIFT = (480.0, -26.0)          # east, north m: what the 2nd edition's grade-line placement needed (option C)
SEED, N, PORT, FAR_KM = 325, 20, 8802, 20
KNOWN_FAULTS = {("85", "W"), ("88", "W")}


def metres(a, b):
    """(east, north) from lon/lat a to lon/lat b."""
    return ((b[0] - a[0]) * 111320 * math.cos(math.radians(a[1])), (b[1] - a[1]) * 110574)


def load():
    return json.loads((W / "live.json").read_text())


def prep():
    d = load()
    twin = {(str(r["sheet_number"]), r["sheet_half"]): r for r in d["second"] if r["bbox"]}
    centre = lambda r: ((r["bbox"][0] + r["bbox"][2]) / 2, (r["bbox"][1] + r["bbox"][3]) / 2)
    suspects, eligible = [], []
    for r in d["first"]:
        if r["status"] != "public" or r["id"] not in d["ann"]:
            continue
        key = (str(r["sheet_number"]), r["sheet_half"])
        t = twin.get(key)
        off = metres(centre(r), centre(t)) if t else None
        far = off is not None and math.hypot(*off) > FAR_KM * 1000
        if far or key in KNOWN_FAULTS:
            suspects.append({"id": r["id"], "name": r["name"], "sheet": f"{key[0]} {key[1]}",
                             "to_2nd_edition_km": None if off is None else [round(v / 1000, 1) for v in off]})
        else:
            eligible.append(r["id"])
    sample = random.Random(SEED).sample(sorted(eligible), N)
    unplaced = [r["id"] for r in d["first"] if not r["is_georeferenced"]]
    out = {"read_at": d["read_at"], "shift_m": SHIFT, "seed": SEED, "eligible": len(eligible), "sample": sample,
           "suspects": suspects, "unplaced": unplaced}
    (W / "plan.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(f"eligible {len(eligible)} | sample {len(sample)} | suspects {len(suspects)} | unplaced {len(unplaced)}")
    for s in suspects:
        print("  suspect:", s["sheet"], s["name"].split(" — ")[-1], s["to_2nd_edition_km"])


def setup():
    d, plan = load(), json.loads((W / "plan.json").read_text())
    names = {r["id"]: r["name"].split(" — ")[-1] for r in d["first"]}
    suspects = {s["id"] for s in plan["suspects"]}
    eligible = sorted(r["id"] for r in d["first"] if r["status"] == "public" and r["id"] in d["ann"] and r["id"] not in suspects)
    rest = [s for s in eligible if s not in set(plan["sample"])]
    assert len(eligible) == plan["eligible"] and len(rest) == len(eligible) - N
    assert not (W / "draw.json").exists(), "the draw is made once"
    (W / "draw.json").write_text(json.dumps(
        {"sheets": [{"sheet": s, "name": names[s]} for s in plan["sample"]],
         "reserve": random.Random(f"{SEED}:reserve").sample(rest, len(rest))}, indent=1, ensure_ascii=False))
    print(f"sheets {len(plan['sample'])} | reserve {len(rest)}")


def adapt(spares=0):
    """Point the blind-test page at the 1st edition: its live annotations, names, sizes and files."""
    d = load()
    rows = {r["id"]: r for r in d["first"]}
    B.OUT, B.PICS, B.POINTS, B.PORT, B.SPARE = W, W / "pictures", W / "points.json", PORT, spares
    B.published = lambda sid: d["ann"][sid]                       # "published" here = the live placement
    B.sheet_names = lambda: {s: r["name"].split(" — ")[-1] for s, r in rows.items()}
    B.sheet_sizes = lambda: {s: [a["items"][0]["target"]["source"][k] for k in ("width", "height")] for s, a in d["ann"].items()}
    B.sheet_base = lambda sid: rows[sid]["iiif_image"]


def fetch():
    adapt(int(sys.argv[2]) if len(sys.argv) > 2 else 0)
    B.fetch()


def serve():
    adapt()
    B.serve()


def score():
    adapt()
    P = B.load_points()
    sheets, live, cand, moves = [], [], [], []
    for sid in B.queue(P):
        v = P["sheets"].get(sid)
        if not v or len(v["pairs"]) < 2:
            continue
        lat, lon = np.array([p["modern"] for p in v["pairs"]], float).T
        at = B.warp(B.published(sid))([p["pixel"] for p in v["pairs"]])
        e = (lon - at[:, 0]) * 111320 * np.cos(np.radians(lat))       # click minus live placement, metres
        n = (lat - at[:, 1]) * 110574
        a, b = np.hypot(e, n), np.hypot(e - SHIFT[0], n - SHIFT[1])
        moves += list(zip(e, n))
        live += list(a)
        cand += list(b)
        sheets.append({"id": sid, "name": v["name"], "points": len(a),
                       "live_m": round(float(np.median(a))), "candidate_m": round(float(np.median(b)))})
    closer = sum(s["candidate_m"] < s["live_m"] for s in sheets)
    left = [v["name"] for v in P["sheets"].values() if v.get("done") and len(v["pairs"]) < 2]
    p90 = lambda v: round(float(np.percentile(v, 90)))
    out = {"scored_sheets": len(sheets), "points": len(live), "candidate_closer_on": closer, "left": left,
           "closer_if_left_count_as_not": f"{closer} of {len(sheets) + len(left)}"}
    if sheets:
        out.update(median_live_m=round(st.median(live)), median_candidate_m=round(st.median(cand)),
                   p90_live_m=p90(live), p90_candidate_m=p90(cand),
                   best_median_shift_m=[round(st.median(e for e, _ in moves)), round(st.median(n for _, n in moves))])
    out["verdict"] = ("no verdict: fewer than 16 sheets" if len(sheets) < 16 else
                      "pass" if closer >= 0.75 * len(sheets) and out["median_live_m"] - out["median_candidate_m"] >= 150 else "fail")
    if P["repeat_done"]:
        rep = [float(B.metres(np.array([P["sheets"][s]["pairs"][i]["modern"][::-1]]), *r["modern"])[0])
               for r in P["repeat_done"] for s, i in [r["of"]]]
        out["reader_repeat_m"] = {"points": len(rep), "median": round(st.median(rep)), "worst": round(max(rep))}
    out["sheets"] = sheets
    (W / "score.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps({k: v for k, v in out.items() if k != "sheets"}, ensure_ascii=False))


if __name__ == "__main__":
    {"prep": prep, "setup": setup, "fetch": fetch, "serve": serve, "score": score}[sys.argv[1]]()
