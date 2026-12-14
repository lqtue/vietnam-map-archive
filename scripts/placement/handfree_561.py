#!/usr/bin/env python3
"""Hand-list check for the 2nd edition. Rule: docs/research/hand-lists-561.md (written before this ran).
A placed sheet whose frame came from a hand list (trial `rule` not 'standard cell' / 'long frame') keeps its placement
only if the catalogue record's rectangle agrees with the frame to 0.5 km on all four edges, and no veto fires.
Writes work/indochine-100k/grid-trial-561-v2.json (the refined trial plus hand_list / frame_check / needs_person per sheet)
and handfree-check-561.json (step 0, false vetoes, planted errors). Reads, never writes, the older files.
The hand lists in grid_trial_561.py are not read here."""
import json, sys
from pathlib import Path
import numpy as np
from pyproj import Transformer
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "work/placement"))
from vma_place.paths import W, MW

TOL = 0.5            # km, each edge
TICK_TOL = 0.1       # degree outside the frame's range
STEP0_MAX = 0.3      # km, median edge difference on list-free sheets
LIST_FREE = {"standard cell", "long frame: side from the stored record"}
GRADE, PARIS = 0.9, 2.33722917
BONNE = f"+proj=bonne +lat_1=17.1 +lon_0={115 * GRADE + PARIS} +x_0=700000 +y_0=1000000 +ellps=clrk80ign +units=m +no_defs"
INV = Transformer.from_crs(BONNE, "+proj=longlat +ellps=clrk80ign +no_defs", always_xy=True)
REASON = "S16 frame value from a hand list"

trial = json.loads((W / "grid-trial-561-refined.json").read_text())
cells = {r["sheet"]: r for r in json.loads((W / "grid-cells-561.json").read_text())["rows"]}
ruler = {n: v for n, v in json.loads((W / "grid-ruler-561.json").read_text()).items() if "width_km" in v}
ticks = {}
for v in json.loads((MW / "tick-v3-all/accepts.json").read_text()).values():
    if v["accepted"]: ticks.setdefault(v["map_id"], []).append((v["axis"], v["target"]))
NAME = {s["sheet"]: s["name"] for s in trial["sheets"]}
NAMES = {}
for n in NAME.values(): NAMES[n] = NAMES.get(n, 0) + 1

def record_rect(sid):
    c = cells[sid]; cx, cy = c["x_left"] + 18.75 + c["centre_off_km"][0], c["y_bottom"] + 25 + c["centre_off_km"][1]
    return [cx - c["width_km"] / 2, cx + c["width_km"] / 2, cy - c["height_km"] / 2, cy + c["height_km"] / 2]

def edge_gap(h, m): return [round(abs(a - b), 3) for a, b in zip(h, m)]

def grades(rect):
    x0, x1, y0, y1 = rect
    gx, gy = np.meshgrid(np.linspace(x0, x1, 5), np.linspace(y0, y1, 5))
    lon, lat = INV.transform(gx.ravel() * 1000, gy.ravel() * 1000)
    return ((lon.min() - PARIS) / GRADE, (lon.max() - PARIS) / GRADE), ((lat.min()) / GRADE, (lat.max()) / GRADE)   # Paris meridian: lat has no offset

def vetoes(sid, rect):
    out = []
    r = ruler.get(NAME[sid]) if NAMES[NAME[sid]] == 1 else None      # the ruler file is keyed by name
    if r and (abs(r["width_km"] - (rect[1] - rect[0])) > TOL or abs(r["height_km"] - (rect[3] - rect[2])) > TOL):
        out.append(f"grid ruler: {r['width_km']} x {r['height_km']} km")
    (lo, hi), (la, lb) = grades(rect); t = TICK_TOL / GRADE
    for axis, v in ticks.get(sid, []):
        a, b = (lo, hi) if axis == "longitude" else (la, lb)
        if v < a - t or v > b + t: out.append(f"tick {axis} {v} outside {a:.2f}..{b:.2f}")
    return out

def decide(sid, rect):
    m = record_rect(sid); gap = edge_gap(rect, m); v = vetoes(sid, rect)
    return (max(gap) <= TOL and not v), gap, m, v

res = {"rule": "docs/research/hand-lists-561.md", "tol_km": TOL, "tick_tol_deg": TICK_TOL}
free = [s for s in trial["sheets"] if s["rule"] in LIST_FREE]
dep = [s for s in trial["sheets"] if s["rule"] not in LIST_FREE]
# step 0 and false vetoes on the list-free sheets (every one of them, placed or not: they all use the same record)
g0 = [g for s in free for g in edge_gap(s["frame_km"], record_rect(s["sheet"]))]
fv = {s["sheet"][:8] + " " + s["name"]: vetoes(s["sheet"], s["frame_km"]) for s in free}
fv = {n: v for n, v in fv.items() if v}
res["step0"] = {"sheets": len(free), "median_edge_gap_km": round(float(np.median(g0)), 3), "p95": round(float(np.percentile(g0, 95)), 3),
                "max": round(float(max(g0)), 3), "bar": STEP0_MAX, "verdict": "pass" if np.median(g0) < STEP0_MAX else "FAIL"}
res["false_vetoes"] = {"sheets": len(free), "fired": len(fv), "detail": fv}
# the dependent sheets
rows, plants = {}, {"n": 0, "kept": []}
for s in dep:
    ok, gap, m, v = decide(s["sheet"], s["frame_km"])
    rows[s["sheet"]] = {"name": s["name"], "rule": s["rule"], "frame_km": s["frame_km"], "record_km": [round(x, 2) for x in m], "edge_gap_km": gap,
                       "vetoes": v, "keep": bool(ok)}
    for e in range(4):
        for d in (-5, -2.5, -1, 1, 2.5, 5):
            f = list(s["frame_km"]); f[e] += d
            plants["n"] += 1
            if decide(s["sheet"], f)[0]: plants["kept"].append([s["name"], s["sheet"][:8], e, d])
on_kept = [k for k in plants["kept"] if rows[next(i for i in rows if i.startswith(k[1]))]["keep"]]   # amendment 1: plants count on sheets the rule keeps
res["plants"] = {"n": plants["n"], "kept_any_dependent_sheet": plants["kept"], "kept_on_sheets_the_rule_keeps": on_kept,
                 "verdict_strict": "pass" if not plants["kept"] else "FAIL", "verdict_amended": "pass" if not on_kept else "FAIL"}
res["sheets"] = rows
Path(W / "handfree-check-561.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
out = []
for s in trial["sheets"]:
    t = dict(s); r = rows.get(s["sheet"])
    t["hand_list"] = r is not None
    if r:
        t["frame_check"] = {k: r[k] for k in ("record_km", "edge_gap_km", "vetoes")}
        t["frame_source"] = "catalogue record (hand value confirmed to 0.5 km)" if r["keep"] else "hand list, not confirmed"
        if not r["keep"]: t["needs_person"] = REASON
    else: t["frame_source"] = "catalogue lattice cell + automatic corners"
    out.append(t)
Path(W / "grid-trial-561-v2.json").write_text(json.dumps({**{k: v for k, v in trial.items() if k != "sheets"}, "hand_lists": "check only", "sheets": out}, ensure_ascii=False, indent=1))
print(json.dumps({k: res[k] for k in ("step0", "false_vetoes", "plants")}, ensure_ascii=False, indent=1))
for n, r in rows.items(): print(("KEEP " if r["keep"] else "PERSON"), r["name"], r["rule"], r["edge_gap_km"], r["vetoes"])
