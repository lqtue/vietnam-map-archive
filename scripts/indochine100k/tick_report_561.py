"""Apply the rule in docs/research/terrain-coast-561.md ('Tick check on all sheets') to tick-edges-561.json.
Report only. Run from the main checkout root:  python3 <worktree>/scripts/indochine100k/tick_report_561.py
Writes <worktree>/work/indochine-100k/tick-report-561.json."""
import csv, glob, json, math
from pathlib import Path
import numpy as np
W = Path(__file__).resolve().parents[2] / "work/indochine-100k"
S = {}
for f in glob.glob("work/indochine-100k/*-*-*-*-*.json"):
    d = json.load(open(f))
    if isinstance(d, dict) and "grades" in d and "wgs84" in d: S[d["id"]] = d
ids = [r["sheet"] for r in csv.DictReader((W / "correction-561-d-table.csv").open())]
T = json.loads((W / "tick-edges-561.json").read_text())
read = {i for i in ids if i in T and "error" not in T[i] and T[i]["top"]["ok"] and T[i]["bottom"]["ok"]}
failed = [i for i in ids if i not in T or "error" in T[i]]

def mpg(i): return 0.9 * 111320 * math.cos(math.radians(S[i]["wgs84"]["NW"][1]))   # metres per grade of longitude
pairs = []
for a in ids:                       # a west of b: same stored top latitude, a's east grade = b's west grade
    for b in ids:
        g, h = S[a]["grades"], S[b]["grades"]
        if a != b and abs(g["NW"][1] - h["NW"][1]) <= 0.02 and abs(g["SE"][0] - h["NW"][0]) <= 0.02:
            p = {"west": a, "east": b, "stored_gap_m": round((h["NW"][0] - g["SE"][0]) * mpg(a)), "both_read": a in read and b in read}
            if p["both_read"]:
                p["tick_gap_m"] = [round((T[b][e]["left_grade"] - T[a][e]["right_grade"]) * mpg(a)) for e in ("top", "bottom")]
                p["agrees"] = max(abs(x) for x in p["tick_gap_m"]) <= 100
            pairs.append(p)
both = [p for p in pairs if p["both_read"]]
share = sum(p["agrees"] for p in both) / len(both) if both else 0.0

groups = {"counts": [], "disagrees_with_all": [], "no_read_partner": []}
for i in sorted(read):
    mine = [p for p in both if i in (p["west"], p["east"])]
    groups["counts" if any(p["agrees"] for p in mine) else "disagrees_with_all" if mine else "no_read_partner"].append(i)

def corners(i):
    v = np.array([T[i][e][f"stored_minus_ticks_{s}_m"] for e in ("top", "bottom") for s in ("left", "right")], float)
    return {"sheet": i, "name": S[i]["name"], "corners_tl_tr_bl_br_m": v.astype(int).tolist(),
            "mean_m": round(float(v.mean())), "left_over_m": round(float(np.abs(v - v.mean()).max()))}
def spread(rows, key):
    v = np.abs([r[key] for r in rows])
    return {"median": round(float(np.median(v))), "p90": round(float(np.percentile(v, 90)))} if len(v) else None
rows = [corners(i) for i in groups["counts"]]
shape = [x["sheet"] for x in json.loads((W / "shape-gap-561.json").read_text())["sheets"]]
out = {"population": len(ids), "read": len(read), "failed_to_load": len(failed), "rejected": len(ids) - len(read) - len(failed),
       "pairs_total": len(pairs), "pairs_both_read": len(both), "pairs_agree": sum(p["agrees"] for p in both),
       "share_agree": round(share, 3), "method_trusted": share >= 0.8,
       "pair_abs_gap_from_ticks_m": spread([{"g": g} for p in both for g in p["tick_gap_m"]], "g"),
       "same_pairs_abs_gap_stored_m": spread(both, "stored_gap_m"),
       "sheets": {k: len(v) for k, v in groups.items()}}
if out["method_trusted"]:
    out["abs_mean_m"], out["left_over_m"] = spread(rows, "mean_m"), spread(rows, "left_over_m")
    out["shape_gap_sheets"] = [{"name": S[i]["name"], "status": next((k for k, v in groups.items() if i in v), "not read"),
                                **({"left_over_m": corners(i)["left_over_m"]} if i in read else {})} for i in shape]
    out["rows"] = rows
out["disagrees_with_all"] = [S[i]["name"] for i in groups["disagrees_with_all"]]
out["no_read_partner"] = [S[i]["name"] for i in groups["no_read_partner"]]
out["not_read"] = [S[i]["name"] for i in ids if i not in read]
(W / "tick-report-561.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
print(json.dumps({k: v for k, v in out.items() if k not in ("rows", "not_read")}, ensure_ascii=False, indent=1))
