"""Series 561, option C, DRY RUN: new corners for every sheet with stored corners. Writes nothing to production.
Part 1 (sourced): +11.25 arc-seconds of longitude east (Survey of India 1947, osm-check-561.md).
Part 2 (measured): the pooled-click residual from work/indochine-100k/origin-shift-561.json (option_c), in metres.
Run from the main checkout root:  python3 <worktree>/scripts/indochine100k/correction_561_c.py
Outputs: work/indochine-100k/correction-561-c/<sheet>.json (copies, untracked; originals untouched) and
<worktree>/work/indochine-100k/correction-561-c-table.csv (tracked)."""
import csv, json, math
from pathlib import Path
W = Path(__file__).resolve().parents[2] / "work/indochine-100k"
SHEETS = Path("work/indochine-100k"); OUT = SHEETS / "correction-561-c"; OUT.mkdir(exist_ok=True)
oc = json.loads((W / "origin-shift-561.json").read_text())["option_c"]
SRC_LON = oc["sourced_east_arcsec"] / 3600.0                 # degrees of longitude, east
RES_E, RES_N = -oc["residual_east_m_median"], -oc["residual_north_m_median"]   # metres: move east by +152.6, north by -25.7
CORNERS = ("NW", "NE", "SE", "SW")
FLAG = {"Phu Diên Châu (W)": "misplaced catalogue lat -1.0", "Ban Khana (W)": "misplaced catalogue lon -0.4", "Kralanh (W)": "misplaced catalogue lon -0.8"}
def move(lon, lat):
    return lon + SRC_LON + RES_E / (111320 * math.cos(math.radians(lat))), lat + RES_N / 110574
rows = []
for f in sorted(SHEETS.glob("*-*-*-*-*.json")):
    d = json.loads(f.read_text())
    if not isinstance(d, dict) or "wgs84" not in d or "corners" not in d: continue
    new = {c: list(move(*d["wgs84"][c])) for c in CORNERS}
    lat = sum(d["wgs84"][c][1] for c in CORNERS) / 4
    de = (new["NW"][0] - d["wgs84"]["NW"][0]) * 111320 * math.cos(math.radians(lat)); dn = (new["NW"][1] - d["wgs84"]["NW"][1]) * 110574
    d["wgs84_original"] = d["wgs84"]; d["wgs84"] = new
    d["correction_applied"] = {"sourced_east_arcsec": oc["sourced_east_arcsec"], "residual_east_m": RES_E, "residual_north_m": RES_N, "dry_run": True}
    (OUT / f.name).write_text(json.dumps(d))
    rows.append({"sheet": d["id"], "name": d.get("name"), "centre_lat": round(lat, 3), "east_m": round(de), "north_m": round(dn),
                 "flag": FLAG.get(d.get("name"), ""), "placed_from": d.get("placed_from", "")[:60]})
with open(W / "correction-561-c-table.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
es = sorted(r["east_m"] for r in rows)
print(len(rows), "sheets; east shift m min/median/max", es[0], es[len(es) // 2], es[-1], "; north", rows[0]["north_m"])
print([r["name"] for r in rows if r["flag"]])
