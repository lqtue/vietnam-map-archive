#!/usr/bin/env python3
"""1st edition (series 325): place sheets from their frame corners on the Bonne km grid (as the 2nd edition is placed).
Local only: writes work/indochine-100k/place-61-325/grid-place.json; changes no sheet anywhere. Rule:
docs/research/place-61-325.md ('Placement on the km grid').

61 clicked sheets: each frame corner -> km through the sheet's own grade-line fit -> snapped to the nearest
37.5 km (east) / 50 km (north) line if within SNAP km; GCP = clicked pixel (full scan px) -> snapped km -> lon/lat.
  - a corner off the grid with its side-mate off by the same amount on the same axis: widened frame, keep the fitted km;
  - a lone corner off the grid: click fault, dropped (3 GCPs) and listed for a re-click;
  - no grade fit at all: not placed here.
Checks (print against itself, and against neighbours; none is a ground check):
  A. grade crossings' miss from the grid placement (two readings of the same print);
  B. the 2nd-edition twin: centre distance to the 2nd-edition sheet over the same cell (published, so shifted +514/-27);
  C. the 159 live 1st-edition sheets: their 4 corner GCPs on the same grid (how far live sits from the cells it joins).
Shift: positions here are unshifted (as the 159 live). The tested +480/-26 m goes on all 220 at once, only on Tuệ's yes."""
import json, math
from pathlib import Path
import numpy as np
from pyproj import Transformer

ROOT = Path(__file__).resolve().parents[2] / "work/indochine-100k"
W = ROOT / "place-61-325"
B = "+proj=bonne +lat_1=17.1 +lon_0=105.8372291667 +ellps=clrk80ign +units=m +no_defs"
FWD = Transformer.from_crs("+proj=longlat +ellps=clrk80ign +no_defs", B, always_xy=True)
INV = Transformer.from_crs(B, "+proj=longlat +ellps=clrk80ign +no_defs", always_xy=True)
CW, CH, SNAP = 37.5, 50.0, 0.5
CORNERS = ["top left", "top right", "bottom right", "bottom left"]
MATE = {"top left": {"x": "bottom left", "y": "top right"}, "top right": {"x": "bottom right", "y": "top left"},
        "bottom right": {"x": "top right", "y": "bottom left"}, "bottom left": {"x": "top left", "y": "bottom right"}}


def km(lon, lat):
    x, y = FWD.transform(lon, lat)
    return x / 1000, y / 1000


def ll(x, y):
    return INV.transform(x * 1000, y * 1000)


def snap(v, step):
    return step * round(v / step)


def place(rec, fit):
    A = np.array(fit["affine"])
    raw = {c: np.array(km(*(np.array([*rec["frame"][c], 1]) @ A))) for c in CORNERS}
    off = {c: (raw[c][0] - snap(raw[c][0], CW), raw[c][1] - snap(raw[c][1], CH)) for c in CORNERS}
    out, notes, dropped = {}, [], []
    for c in CORNERS:
        x, y = raw[c]
        ox, oy = off[c]
        bad_x, bad_y = abs(ox) > SNAP, abs(oy) > SNAP
        wide_x = bad_x and abs(off[MATE[c]["x"]][0] - ox) <= SNAP     # side-mate on the same vertical side, same offset
        wide_y = bad_y and abs(off[MATE[c]["y"]][1] - oy) <= SNAP
        if (bad_x and not wide_x) or (bad_y and not wide_y):
            dropped.append(c)
            continue
        out[c] = [x if wide_x else snap(x, CW), y if wide_y else snap(y, CH)]
        if wide_x or wide_y:
            notes.append(f"{c}: widened frame ({ox:+.2f}, {oy:+.2f} km kept)")
    return raw, out, notes, dropped


def main():
    P = json.loads((W / "points.json").read_text())["sheets"]
    F = json.loads((W / "fit.json").read_text())
    L = {o["id"]: o for o in json.loads((W / "list.json").read_text())}
    live = json.loads((ROOT / "first-325/live.json").read_text())
    second = [s for s in live["second"] if s.get("bbox")]
    rows, notplaced = [], []
    for sid, rec in P.items():
        fit = F.get(sid, {})
        if len(rec.get("frame", {})) < 4 or "affine" not in fit:
            notplaced.append(dict(id=sid, name=L[sid]["name"], why="no grade fit" if "affine" not in fit else "corners missing"))
            continue
        raw, kmc, notes, dropped = place(rec, fit)
        if len(kmc) < 3:
            notplaced.append(dict(id=sid, name=L[sid]["name"], why=f"{len(dropped)} corners off the grid"))
            continue
        # frame clicks are half-size px; GCPs are full scan px (twice)
        gcps = [dict(px=[2 * rec["frame"][c][0], 2 * rec["frame"][c][1]], km=kmc[c], lonlat=list(ll(*kmc[c]))) for c in kmc]
        # pixel -> km map from the GCPs (first order), for the checks
        X = np.array([[g["px"][0] / 2, g["px"][1] / 2, 1] for g in gcps]); Y = np.array([g["km"] for g in gcps])
        M = np.linalg.lstsq(X, Y, rcond=None)[0]
        frame_resid_m = float(np.abs(X @ M - Y).max() * 1000) if len(gcps) == 4 else None
        # A: grade crossings
        a = []
        for p in rec["pairs"]:
            gx, gy = km(p["lon"], p["lat"])
            x, y = np.array([*p["px"], 1]) @ M
            a.append(math.hypot(x - gx, y - gy) * 1000)
        # B: 2nd-edition twin over the same cell centre
        xs, ys = [g["km"][0] for g in gcps], [g["km"][1] for g in gcps]
        cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2     # middle of the rectangle (3 or 4 corners)
        clon, clat = ll(cx, cy)
        tw = [s for s in second if s["bbox"][0] <= clon <= s["bbox"][2] and s["bbox"][1] <= clat <= s["bbox"][3]]
        twin = None
        if tw:
            t = min(tw, key=lambda s: (s["bbox"][2] - s["bbox"][0]) * (s["bbox"][3] - s["bbox"][1]))
            tx, ty = km((t["bbox"][0] + t["bbox"][2]) / 2, (t["bbox"][1] + t["bbox"][3]) / 2)
            twin = dict(name=t["name"], east_m=round((tx - cx) * 1000), north_m=round((ty - cy) * 1000))
        rows.append(dict(id=sid, name=L[sid]["name"], number=L[sid]["number"], half=L[sid]["half"], gcps=gcps,
                         dropped=dropped, notes=notes, frame_resid_m=None if frame_resid_m is None else round(frame_resid_m),
                         grade_miss_m=dict(median=round(float(np.median(a))), max=round(float(np.max(a)))), twin=twin,
                         grade_fit_status=fit["status"]))
    # C: the 159 live sheets on the same grid
    c_rows = []
    for s in live["first"]:
        ann = live["ann"].get(s["id"])
        if not ann:
            continue
        feats = ann["items"][0]["body"]["features"]
        offs = []
        for f in feats:
            x, y = km(*f["geometry"]["coordinates"])
            offs.append([x - snap(x, CW), y - snap(y, CH)])
        o = np.array(offs)
        c_rows.append(dict(id=s["id"], name=s["name"], n=len(feats), median_off_m=[round(float(np.median(o[:, 0])) * 1000), round(float(np.median(o[:, 1])) * 1000)],
                           worst_km=round(float(np.abs(o).max()), 2)))
    # D: cell identity against the 2nd edition's cells (grid-cells-561.json, all 348 trial rows incl. drafts; false origin 700/1000 km)
    cells2 = {}
    for r in json.loads((ROOT / "grid-cells-561.json").read_text())["rows"]:
        cells2.setdefault((round(r["x_left"] - 700, 1), round(r["y_bottom"] - 1000, 1)), []).append(r["name"])
    def cell(x, y):
        return (round(CW * math.floor(x / CW), 1), round(CH * math.floor(y / CH), 1))
    for r in rows:
        xs, ys = [g["km"][0] for g in r["gcps"]], [g["km"][1] for g in r["gcps"]]
        r["cell"] = cell((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2)
        r["second_in_cell"] = cells2.get(r["cell"], [])
    # E: joins. Live sheets' cells from their corner points; a new sheet bordering an off-grid live sheet needs a look.
    for c in c_rows:
        feats = live["ann"][c["id"]]["items"][0]["body"]["features"]
        k = np.mean([km(*f["geometry"]["coordinates"]) for f in feats], 0)
        c["cell"] = cell(*k)
    off_live = {tuple(c["cell"]): c for c in c_rows if c["worst_km"] > SNAP}
    for r in rows:
        x, y = r["cell"]
        r["borders_off_grid_live"] = [off_live[n]["name"] for n in [(round(x + CW, 1), y), (round(x - CW, 1), y), (x, y + CH), (x, y - CH)] if n in off_live]
    ga = [r["grade_miss_m"]["median"] for r in rows]
    tw = [math.hypot(r["twin"]["east_m"], r["twin"]["north_m"]) for r in rows if r["twin"]]
    lo = np.array([r["median_off_m"] for r in c_rows if r["worst_km"] <= SNAP])
    ok = [r for r in rows if r["grade_fit_status"].startswith("pass")]
    summary = dict(placed=len(rows), placed_fit_passes=len(ok),
                   placed_fit_failed=[(r["name"], r["grade_fit_status"]) for r in rows if not r["grade_fit_status"].startswith("pass")],
                   not_placed=notplaced,
                   D_cell=dict(no_2nd_edition_sheet_in_cell=[(r["name"], r["cell"]) for r in rows if not r["second_in_cell"]],
                               pairs=[(r["name"], r["second_in_cell"]) for r in rows]),
                   E_joins_to_look_at=[(r["name"], r["borders_off_grid_live"]) for r in rows if r["borders_off_grid_live"]],
                   with_dropped_corner=[(r["name"], r["dropped"]) for r in rows if r["dropped"]],
                   widened=[(r["name"], r["notes"]) for r in rows if r["notes"]],
                   A_grade_miss_m=dict(median_of_sheet_medians=round(float(np.median(ga))), worst_sheet=max(rows, key=lambda r: r["grade_miss_m"]["max"])["name"],
                                       sheets_max_over_100m=[(r["name"], r["grade_miss_m"]["max"]) for r in rows if r["grade_miss_m"]["max"] > 100]),
                   B_twin_m=dict(sheets=len(tw), median=round(float(np.median(tw))), over_1500=[(r["name"], r["twin"]) for r in rows if r["twin"] and math.hypot(r["twin"]["east_m"], r["twin"]["north_m"]) > 1500],
                                 no_twin=[r["name"] for r in rows if not r["twin"]]),
                   C_live_159=dict(sheets=len(c_rows), on_grid_within_500m=int(len(lo)), median_off_m=[round(float(np.median(lo[:, 0]))), round(float(np.median(lo[:, 1])))] if len(lo) else None,
                                   off_grid=sorted([(r["name"], r["worst_km"]) for r in c_rows if r["worst_km"] > SNAP], key=lambda t: -t[1])))
    (W / "grid-place.json").write_text(json.dumps(dict(summary=summary, rows=rows, live_159=c_rows), indent=1, ensure_ascii=False))
    print(json.dumps(summary, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
