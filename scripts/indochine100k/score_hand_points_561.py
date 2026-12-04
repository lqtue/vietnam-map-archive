"""Score the hand points from the approve page by the rule in docs/research/terrain-coast-561.md
('Hand points on the approve page'), written and committed before any point was clicked.
A sheet is a hand check if it has 3+ pairs clicked on the live placement and all lie within 150 m of their median.
Its median supports terrain (or option C) if within 250 m of it in BOTH east and north; both or neither = no verdict.
Run from the main checkout root:  python3 <worktree>/scripts/indochine100k/score_hand_points_561.py [points.json]
Writes <worktree>/work/indochine-100k/hand-points-score-561.json (with the pairs, so the numbers reproduce from the repo)."""
import csv, json, math, sys
from pathlib import Path
from statistics import median
W = Path(__file__).resolve().parents[2] / "work/indochine-100k"
SPREAD_M, MATCH_M, MIN_PAIRS = 150, 250, 3
src = Path(sys.argv[1] if len(sys.argv) > 1 else "work/indochine-100k/approve-561-points.json")
fit = {r["sheet"]: (r["east_m"], r["north_m"]) for r in json.loads((W / "terrain-pool-read-561.json").read_text())["rows"] if r["accepted"]}
optc = {r["sheet"]: (float(r["east_m"]), float(r["north_m"])) for r in csv.DictReader((W / "correction-561-c-table.csv").open())}
rows = []
for sid, v in json.loads(src.read_text()).items():
    P = [p for p in v["pairs"] if p["view"] == "live"]
    row = {"sheet": sid, "name": v["name"], "pairs": len(P), "dropped_not_live": len(v["pairs"]) - len(P)}
    if P:
        m = (median(p["east_m"] for p in P), median(p["north_m"] for p in P))
        far = max(math.dist((p["east_m"], p["north_m"]), m) for p in P)
        row.update(median_east_m=round(m[0]), median_north_m=round(m[1]), farthest_m=round(far),
                   terrain=fit.get(sid), option_c=optc.get(sid))
        check = len(P) >= MIN_PAIRS and far <= SPREAD_M
        near = lambda t: t is not None and abs(m[0] - t[0]) <= MATCH_M and abs(m[1] - t[1]) <= MATCH_M
        t, c = near(fit.get(sid)), near(optc.get(sid))
        row["verdict"] = ("correction points only" if not check else "supports terrain" if t and not c else
                          "supports option C" if c and not t else "no verdict: both" if t else "no verdict: neither")
    else:
        row["verdict"] = "no live pairs"
    row["points"] = P
    rows.append(row)
if len(sys.argv) < 2:
    (W / "hand-points-score-561.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1))
for r in rows:
    print(f"{r['name']:20s} n={r['pairs']} median {r.get('median_east_m')}/{r.get('median_north_m')} far {r.get('farthest_m')} "
          f"terrain {r.get('terrain')} C {r.get('option_c')} -> {r['verdict']}")
