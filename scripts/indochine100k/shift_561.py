"""Series 561: the 480 m longitude correction as COPIES of the sheet files (osm-check-561.md). Originals are not touched.
Run from the main checkout root:  python3 <this>
Writes work/indochine-100k/shift-561/<sheet>.json (wgs84 corners moved by the round-1 shift, subtracted) and
shift-561-summary.json in the worktree (tracked): per-sheet before/after against the OSM clicks of rounds 1 and 2."""
import json, math, statistics as st
from pathlib import Path
HERE = Path(__file__).resolve(); TRACKED = HERE.parents[2] / "work/indochine-100k"
SHEETS = Path("work/indochine-100k"); OUT = SHEETS / "shift-561"; OUT.mkdir(exist_ok=True)
SE, SN = -480.2, 30.0  # placement minus OSM, round 1 (frozen); corrected = placement - shift
CORNERS = ("NW", "NE", "SE", "SW")
def move(lon, lat): return lon - SE / (111320 * math.cos(math.radians(lat))), lat - SN / 110574
n = 0
for f in sorted(SHEETS.glob("*-*-*-*-*.json")):
    d = json.loads(f.read_text())
    if not isinstance(d, dict) or "wgs84" not in d or "corners" not in d: continue
    d["wgs84_original"] = d["wgs84"]; d["wgs84"] = {c: list(move(*d["wgs84"][c])) for c in CORNERS}
    d["shift_applied_m"] = {"east": -SE, "north": -SN, "source": "osm-check-561 round 1, confirmed round 2"}
    (OUT / f.name).write_text(json.dumps(d)); n += 1
print(n, "sheet copies ->", OUT)
rows = {}
for r, sfx in ((1, ""), (2, "-r2")):
    s = json.loads((TRACKED / f"osm-check-561{sfx}-score.json").read_text())
    for x in s["rows"]: rows.setdefault(x["sheet"], []).append({"round": r, "de": x["de"], "dn": x["dn"]})
summ = []
for sid, v in rows.items():
    raw = [math.hypot(x["de"], x["dn"]) for x in v]; cor = [math.hypot(x["de"] - SE, x["dn"] - SN) for x in v]
    name = json.loads((SHEETS / f"{sid}.json").read_text()).get("name")
    summ.append({"sheet": sid, "name": name, "n": len(v), "rounds": sorted({x["round"] for x in v}),
                 "raw_median_m": round(st.median(raw)), "corrected_median_m": round(st.median(cor))})
summ.sort(key=lambda r: -r["n"])
(TRACKED / "shift-561-summary.json").write_text(json.dumps({"shift": {"east_m": -SE, "north_m": -SN}, "sheets": summ}, indent=1))
for r in summ[:8]: print(r)
