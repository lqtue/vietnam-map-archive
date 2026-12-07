#!/usr/bin/env python3
"""1st edition (series 325): move off-grid live sheets onto their km cells. Rule: docs/research/place-61-325.md
('Moving the off-grid live sheets onto the grid'). Local only: writes work/indochine-100k/offgrid-325/move.json.

    python3 move_offgrid_325.py test15     # the 15 v3-test sheets, from Tuệ's clicks
    python3 move_offgrid_325.py eye        # the sheets v3 found and Tuệ passed (y)"""
import json, math, re, sys, unicodedata
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import place_grid_325 as pg
import frame_finder3_325 as v3

ROOT = pg.ROOT
O = ROOT / "offgrid-325"
CORNERS = pg.CORNERS
CW, CH = pg.CW, pg.CH
MAX_RESID_M = 150


def norm(name):
    s = unicodedata.normalize("NFKD", name)
    s = "".join(ch for ch in s if not unicodedata.combining(ch)).lower()
    half = re.search(r"\((w|e)\)", s)
    base = re.sub(r"\(.*?\)", "", s)
    return re.sub(r"[^a-z]", "", base) + ("|" + half.group(1) if half else "")


def cell_of(x, y):
    return (round(CW * math.floor(x / CW), 1), round(CH * math.floor(y / CH), 1))


def cell_corners(c):
    x, y = c
    return {"top left": [x, y + CH], "top right": [x + CW, y + CH], "bottom right": [x + CW, y], "bottom left": [x, y]}


def run(frames, out_name, cell_override=None, name_settled=()):
    """frames: {sheet id: {corner: [half px x, y]}}; cell_override: {id: cell} from the printed km;
    name_settled: ids whose name check is settled by the printed km (labels.json)."""
    live = json.loads((ROOT / "first-325/live.json").read_text())
    meta = {s["id"]: s for s in live["first"]}
    G = json.loads((ROOT / "place-61-325/grid-place.json").read_text())
    c159 = {r["id"]: r for r in G["live_159"]}
    cells2 = {}
    for r in json.loads((ROOT / "grid-cells-561.json").read_text())["rows"]:
        cells2.setdefault((round(r["x_left"] - 700, 1), round(r["y_bottom"] - 1000, 1)), []).append(r["name"])
    taken = {}                                   # cell -> 1st-edition sheets already there
    for r in G["rows"]:
        taken.setdefault(tuple(r["cell"]), []).append(r["name"] + " (grid-placed)")
    for r in G["live_159"]:
        if r["worst_km"] <= pg.SNAP and r["id"] not in frames:
            taken.setdefault(tuple(r["cell"]), []).append(r["name"] + " (live, on grid)")
    for c, v in _extra_taken.items():
        taken.setdefault(c, []).extend(v)
    rows = []
    for sid, f in frames.items():
        m = meta[sid]
        cell = tuple((cell_override or {}).get(sid, c159[sid]["cell"]))
        row = dict(id=sid, name=m["name"], number=m["sheet_number"], half=m["sheet_half"], cell=cell, held=[], notes=[])
        if not v3.shape_ok(f):
            row["held"].append("1 odd frame")
        sec = cells2.get(cell, [])
        if sid in name_settled:
            row["notes"].append(f"2 settled by the printed km (cell has {sec})")
        elif not sec:
            row["notes"].append("2 no 2nd-edition sheet in cell")
        elif norm(m["name"]) not in {norm(n) for n in sec}:
            row["held"].append(f"2 name: cell has {sec}")
        if cell in taken:
            row["held"].append(f"3 collision: {taken[cell]}")
        kc = cell_corners(cell)
        X = np.array([[*f[c], 1] for c in CORNERS], float); Y = np.array([kc[c] for c in CORNERS])
        M = np.linalg.lstsq(X, Y, rcond=None)[0]
        row["resid_m"] = round(float(np.abs(X @ M - Y).max() * 1000))
        if row["resid_m"] > MAX_RESID_M:
            row["held"].append(f"5 frame does not fit the cell ({row['resid_m']} m)")
        # how far the live corners move
        feats = live["ann"][sid]["items"][0]["body"]["features"]
        mv = [math.hypot(*(np.array([*np.array(ft["properties"]["resourceCoords"]) / 2, 1]) @ M - np.array(pg.km(*ft["geometry"]["coordinates"])))) for ft in feats]
        row["live_corner_move_km"] = round(float(np.median(mv)), 2); row["live_corner_move_max_km"] = round(float(max(mv)), 2)
        row["gcps"] = [dict(px=[2 * f[c][0], 2 * f[c][1]], km=kc[c], lonlat=list(pg.ll(*kc[c]))) for c in CORNERS]
        rows.append(row)
    # 3 among the moved, and 4 W/E pairs
    by_cell = {}
    for r in rows:
        if not r["held"]:
            by_cell.setdefault(r["cell"], []).append(r)
    for c, rs in by_cell.items():
        if len(rs) > 1:
            for r in rs:
                r["held"].append("3 collision among moved")
    pos = {}
    for r in G["rows"]:
        pos[(r["number"], r["half"])] = tuple(r["cell"])
    for r in G["live_159"]:
        if r["worst_km"] <= pg.SNAP:
            mm = meta[r["id"]]; pos[(mm["sheet_number"], mm["sheet_half"])] = tuple(r["cell"])
    for r in rows:
        if not r["held"]:
            pos[(r["number"], r["half"])] = r["cell"]
    for r in rows:
        if r["held"] or r["half"] not in ("W", "E"):
            continue
        other = pos.get((r["number"], "E" if r["half"] == "W" else "W"))
        if other:
            want = (round(r["cell"][0] + (CW if r["half"] == "W" else -CW), 1), r["cell"][1])
            if tuple(other) != want:
                r["held"].append(f"4 W/E pair: other half at {other}, expected {want}")
            else:
                r["notes"].append("4 W/E pair ok")
    placed = [r for r in rows if not r["held"]]
    summary = dict(sheets=len(rows), placed=len(placed), held=[(r["name"], r["held"]) for r in rows if r["held"]],
                   notes=[(r["name"], r["notes"]) for r in rows if r["notes"]],
                   resid_m=[(r["name"], r["resid_m"]) for r in rows],
                   live_move_km=[(r["name"], r["live_corner_move_km"], r["live_corner_move_max_km"]) for r in rows])
    (O / out_name).write_text(json.dumps(dict(summary=summary, rows=rows), indent=1, ensure_ascii=False))
    print(json.dumps(summary, indent=1, ensure_ascii=False))


def test15():
    P = json.loads((ROOT / "v3-test-325/points.json").read_text())["sheets"]
    run({s: r["frame"] for s, r in P.items() if len(r.get("frame", {})) == 4}, "move-test15.json")


def eye():
    """Sheets v3 answered (snapped) and Tuệ passed at the eye check (y)."""
    O2 = ROOT / "offgrid-325"
    F = json.loads((O2 / "found-snapped.json").read_text())
    A = json.loads((O2 / "eye.json").read_text())["answers"]
    run({s: F[s]["frame"] for s, a in A.items() if a == "y"}, "move-eye.json")


def click17():
    """The 17 Tuệ clicked (v3 no answer, or n at the eye check)."""
    P = json.loads((ROOT / "offgrid-325/click/points.json").read_text())["sheets"]
    run({s: r["frame"] for s, r in P.items() if len(r.get("frame", {})) == 4}, "move-click17.json")


def names():
    """The 12 name holds, settled by the printed corner km (offgrid-325/names/labels.json). Other moved sheets count as taken."""
    O2 = ROOT / "offgrid-325"
    lab = json.loads((O2 / "names" / "labels.json").read_text())
    fr = {k: v["frame"] for k, v in json.loads((O2 / "found-snapped.json").read_text()).items() if v["frame"]}
    fr.update({k: v["frame"] for k, v in json.loads((O2 / "click" / "points.json").read_text())["sheets"].items()})
    ids = {r["name"]: r["sheet"] for r in json.loads((O2 / "names" / "list.json").read_text())["sheets"]}
    use = lab["match"] + list(lab["move"])
    over = {ids[n]: lab["move"][n]["cell"] for n in lab["move"]}
    # sheets placed by the other moved sets are taken too
    global _extra_taken
    _extra_taken = {}
    for f in ["move-test15.json", "move-eye.json", "move-click17.json"]:
        for r in json.loads((O2 / f).read_text())["rows"]:
            if not r["held"]:
                _extra_taken.setdefault(tuple(r["cell"]), []).append(r["name"] + " (moved)")
    run({ids[n]: fr[ids[n]] for n in use}, "move-names.json", cell_override=over, name_settled={ids[n] for n in use})


_extra_taken = {}


def printfix():
    """Kralanh (W) and Pnom Koulen (E) to the cells their printed km give (printkm/readings.json, names/labels.json)."""
    global _extra_taken
    O2 = ROOT / "offgrid-325"
    fr = {k: v["frame"] for k, v in json.loads((O2 / "found-snapped.json").read_text()).items() if v["frame"]}
    ids = {v["name"]: k for k, v in json.loads((O2 / "found-snapped.json").read_text()).items()}
    over = {ids["Kralanh (W)"]: [-300.0, -400.0], ids["Pnom Koulen (E)"]: [-187.5, -400.0]}
    _extra_taken = {}
    for f in ["move-test15.json", "move-eye.json", "move-click17.json", "move-names.json"]:
        for r in json.loads((O2 / f).read_text())["rows"]:
            if not r["held"] and r["id"] not in over:
                _extra_taken.setdefault(tuple(r["cell"]), []).append(r["name"] + " (moved)")
    run({i: fr[i] for i in over}, "move-printfix.json", cell_override=over, name_settled=set(over))


if __name__ == "__main__":
    {"test15": test15, "eye": eye, "click17": click17, "names": names, "printfix": printfix}[sys.argv[1]]()
