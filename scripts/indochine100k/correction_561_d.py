"""Series 561, correction D, DRY RUN: option C for most sheets, the sheet's own terrain shift for the outliers.
Outlier = an accepted terrain fit more than 250 m east OR north from the pooled median (terrain-pool-read-561.json): the 23
sheets of the write-up. This cut was chosen AFTER seeing the pooled results; it was not pre-registered. It only picks which
sheets to look at.
Each outlier row also records half_gap_m (top-half against bottom-half terrain fit; large = one sheet's fit is shaky) and
move_diff_m (how far its applied move differs from the other half-sheet's applied move), and the east-west edge between
the two halves, live and after: positive = a strip with no map, negative = overlap. Live halves already overlap by a few
hundred metres and their north and south edges often differ, so only the east-west figure is recorded.
Outliers move by their own terrain (east_m, north_m) from the stored corners. Every other sheet gets option C exactly as in
correction_561_c.py. Sheets with no accepted terrain fit also get option C and are marked 'no terrain witness'.
Writes nothing to production. Run from the main checkout root:  python3 <worktree>/scripts/indochine100k/correction_561_d.py
Outputs: work/indochine-100k/correction-561-d/<sheet>.json (copies, untracked) and
<worktree>/work/indochine-100k/correction-561-d-table.csv (tracked)."""
import csv, json, math, re
from pathlib import Path
W = Path(__file__).resolve().parents[2] / "work/indochine-100k"
SHEETS = Path("work/indochine-100k"); OUT = SHEETS / "correction-561-d"; OUT.mkdir(exist_ok=True)
CUT_M = 250.0
oc = json.loads((W / "origin-shift-561.json").read_text())["option_c"]
SRC_LON = oc["sourced_east_arcsec"] / 3600.0
RES_E, RES_N = -oc["residual_east_m_median"], -oc["residual_north_m_median"]
pool = json.loads((W / "terrain-pool-read-561.json").read_text())
ME, MN = pool["summary"]["pooled_all_accepted"]["east_m"][0], pool["summary"]["pooled_all_accepted"]["north_m"][0]
fit = {r["sheet"]: r for r in pool["rows"] if r["accepted"]}
clicks = {c["name"]: c for c in pool["summary"]["clicks"]}
CORNERS = ("NW", "NE", "SE", "SW")
FLAG = {"Phu Diên Châu (W)": "misplaced catalogue lat -1.0", "Ban Khana (W)": "misplaced catalogue lon -0.4", "Kralanh (W)": "misplaced catalogue lon -0.8"}
def move_c(lon, lat):
    return lon + SRC_LON + RES_E / (111320 * math.cos(math.radians(lat))), lat + RES_N / 110574
def move_m(e, n):
    return lambda lon, lat: (lon + e / (111320 * math.cos(math.radians(lat))), lat + n / 110574)
rows = []
for f in sorted(SHEETS.glob("*-*-*-*-*.json")):
    d = json.loads(f.read_text())
    if not isinstance(d, dict) or "wgs84" not in d or "corners" not in d: continue
    r = fit.get(d["id"]); dist = math.hypot(r["east_m"] - ME, r["north_m"] - MN) if r else None
    outlier = bool(r) and max(abs(r["east_m"] - ME), abs(r["north_m"] - MN)) > CUT_M
    mv = move_m(r["east_m"], r["north_m"]) if outlier else move_c
    new = {c: list(mv(*d["wgs84"][c])) for c in CORNERS}
    lat = sum(d["wgs84"][c][1] for c in CORNERS) / 4
    de = (new["NW"][0] - d["wgs84"]["NW"][0]) * 111320 * math.cos(math.radians(lat)); dn = (new["NW"][1] - d["wgs84"]["NW"][1]) * 110574
    kind = "terrain outlier" if outlier else ("option C" if r else "option C, no terrain witness")
    ck = clicks.get(d.get("name")); ck_note = ""
    if outlier and ck:
        ck_note = f"clicks {ck['clicks'][0]:.0f}/{ck['clicks'][1]:.0f} m, fit-vs-clicks {ck['fit_vs_clicks']} m, tol {ck['tol']}: " + ("agree" if ck["fit_vs_clicks"] <= ck["tol"] else "DISAGREE")
    d["wgs84_original"] = d["wgs84"]; d["wgs84"] = new
    d["correction_applied"] = {"kind": kind, "terrain_east_m": r["east_m"] if r else None, "terrain_north_m": r["north_m"] if r else None, "dry_run": True}
    (OUT / f.name).write_text(json.dumps(d))
    gap = round(math.dist(r["top_half"][:2], r["bottom_half"][:2])) if r else ""
    rows.append({"sheet": d["id"], "name": d.get("name"), "centre_lat": round(lat, 3), "kind": kind, "east_m": round(de), "north_m": round(dn),
                 "dist_from_pool_m": round(dist) if dist is not None else "", "half_gap_m": gap, "move_diff_m": "", "edge_east_live_m": "", "edge_east_after_m": "", "click_check": ck_note,
                 "flag": FLAG.get(d.get("name"), "")})
def half(name):
    m = re.match(r"(.*) \(([WE])\)$", name or "")
    return (m.group(1).replace("-", " "), m.group(2)) if m else (name, None)
by_half = {half(r["name"]): r for r in rows if half(r["name"])[1]}
for r in rows:
    base, h = half(r["name"]); q = by_half.get((base, "E" if h == "W" else "W")) if h else None
    if not q: continue
    r["move_diff_m"] = round(math.hypot(r["east_m"] - q["east_m"], r["north_m"] - q["north_m"]))
    w, e = (r, q) if h == "W" else (q, r)
    dw, de_ = (json.loads((OUT / f"{x['sheet']}.json").read_text()) for x in (w, e))
    for col, key in (("edge_east_live_m", "wgs84_original"), ("edge_east_after_m", "wgs84")):
        r[col] = round(sum((de_[key][a][0] - dw[key][b][0]) * 111320 * math.cos(math.radians(dw[key][b][1]))
                           for a, b in (("NW", "NE"), ("SW", "SE"))) / 2)
with open(W / "correction-561-d-table.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
n_out = sum(r["kind"] == "terrain outlier" for r in rows)
print(f"{len(rows)} sheets; {n_out} terrain outliers; {sum(r['kind'] == 'option C' for r in rows)} option C; "
      f"{sum(r['kind'].endswith('witness') for r in rows)} option C without terrain; pool median {ME}/{MN}")
