"""Step 2 of docs/research/terrain-coast-561.md ('Grid placement'). Report only; changes no sheet.
Run from the main checkout root:  python3 <worktree>/scripts/indochine100k/grid_place_561.py
Writes <worktree>/work/indochine-100k/grid-place-561.json."""
import json, math
from pathlib import Path
import numpy as np
from pyproj import Transformer
import importlib.util
spec = importlib.util.spec_from_file_location("c", Path(__file__).with_name("grid_cells_561.py")); C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
W = C.W
INV = Transformer.from_crs(C.BONNE, "+proj=longlat +ellps=clrk80ign +no_defs", always_xy=True)
SX, SY = json.loads((W / "aside-561.json").read_text())["scan_m_per_px"]
CELLS = {r["sheet"]: r for r in json.loads((W / "grid-cells-561.json").read_text())["rows"]}

def sheet(i):
    return json.loads(Path(f"work/indochine-100k/{i}.json").read_text())

def rectangle(i, name, odd_from_pixels):
    """(x_left, x_right, y_bottom, y_top) km."""
    d, c = sheet(i), CELLS[i]
    w, h = d["quad"]["w"] * SX / 1000, d["quad"]["h"] * SY / 1000
    x0, x1, y0, y1 = c["x_left"], c["x_left"] + C.CW, c["y_bottom"], c["y_bottom"] + C.CH
    if name == "Qui Nhon (E)": return 1037.5, 1037.5 + w, 650 - h, 650.0
    if odd_from_pixels:                       # exploratory: hold the east and north edges
        if abs(w / C.CW - 1) > 0.03: x0 = x1 - w
        if abs(h / C.CH - 1) > 0.03: y0 = y1 - h
    return x0, x1, y0, y1

def mapping(i, rect):
    d = sheet(i); x0, x1, y0, y1 = rect
    px = np.array([d["corners"][c] for c in ("NW", "NE", "SE", "SW")], float)
    km = np.array([[x0, y1], [x1, y1], [x1, y0], [x0, y0]]) * 1000
    A = np.c_[px, np.ones(4)]; M = np.linalg.lstsq(A, km, rcond=None)[0]
    res = float(np.linalg.norm(A @ M - km, axis=1).max())
    return M, res, [float(np.hypot(*M[0])), float(np.hypot(*M[1]))]

def offsets(i, pairs, rect):
    """Metres east, north from the grid position (local datum) to the modern click, per pair."""
    M, res, scale = mapping(i, rect); out = []
    for p in pairs:
        x, y = np.r_[p["pixel"], 1] @ M
        lon, lat = INV.transform(x, y)
        out.append([(p["modern"][1] - lon) * 111320 * math.cos(math.radians(lat)), (p["modern"][0] - lat) * 110574])
    return np.array(out), res, scale

def loso(per_sheet):
    """per_sheet: list of (n_i, 2) offsets -> per-sheet arrays of point misses from the other sheets' shared shift."""
    med = np.array([np.median(o, axis=0) for o in per_sheet])
    return [np.linalg.norm(o - np.median(np.delete(med, k, 0), axis=0), axis=1) for k, o in enumerate(per_sheet)], np.median(med, axis=0)

if __name__ == "__main__":
    one = json.loads((W / "hand-points-561-2026-12-04-spread.json").read_text())
    R = json.loads((W / "refit-561.json").read_text())["rows"]
    G, L, info = [], [], []
    for r in R:
        q = [p for p in one[r["sheet"]]["pairs"] if p["view"] == "live"]
        o, res, scale = offsets(r["sheet"], q, rectangle(r["sheet"], r["name"], False))
        G.append(o); L.append(np.array([[p["east_m"], p["north_m"]] for p in q], float))
        info.append({"sheet": r["sheet"], "name": r["name"], "frame_residual_m": round(res), "m_per_px": [round(v, 3) for v in scale]})
    mg, sg = loso(G); ml, sl = loso(L)
    for x, a, b in zip(info, mg, ml): x.update(grid_miss_m=round(float(np.median(a))), live_miss_m=round(float(np.median(b))))
    pg, pl = float(np.median(np.concatenate(mg))), float(np.median(np.concatenate(ml)))
    better = sum(x["grid_miss_m"] < x["live_miss_m"] for x in info)
    verdict = "pass" if pg <= 0.75 * pl and better >= 16 else "kill" if pg >= pl else "no verdict"
    out = {"points": int(sum(len(o) for o in G)), "pooled_median_miss_m": {"grid": round(pg), "live": round(pl)},
           "pooled_p75_miss_m": {"grid": round(float(np.percentile(np.concatenate(mg), 75))), "live": round(float(np.percentile(np.concatenate(ml), 75)))},
           "sheets_grid_better": better, "of": len(info), "verdict": verdict,
           "shared_shift_m": {"grid": [round(float(v)) for v in sg], "live": [round(float(v)) for v in sl]}, "rows": info}
    # exploratory sets, with the shared shift of the 24
    for key, f, ids, keep in (("round_two", "hand-points-561-2026-12-05-round2.json",
                               [(s["sheet"], s["name"]) for s in json.loads((W / "aside-561.json").read_text())["click"]], lambda p: p.get("round") == 2),
                              ("south_laos", "hand-points-561-2026-12-04.json", None, lambda p: p["view"] == "live")):
        P = json.loads((W / f).read_text()); rows = []
        for i, name in ids or [(i, v["name"]) for i, v in P.items()]:
            q = [p for p in P[i]["pairs"] if keep(p) and "pixel" in p]
            if len(q) < 3: continue
            o, res, scale = offsets(i, q, rectangle(i, name, True))
            lv = np.array([[p["east_m"], p["north_m"]] for p in q], float)
            rows.append({"name": name, "grid_miss_m": round(float(np.median(np.linalg.norm(o - sg, axis=1)))), "live_miss_m": round(float(np.median(np.linalg.norm(lv - sl, axis=1)))),
                         "grid_offset_m": [round(float(v)) for v in np.median(o, axis=0)], "frame_residual_m": round(res)})
        out[key] = rows
    (W / "grid-place-561.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k not in ("rows", "round_two", "south_laos")}))
    for key in ("rows", "round_two", "south_laos"):
        print(key)
        for x in out[key]:
            print(f"  {x['name']:22s} grid {x['grid_miss_m']:5d}  live {x['live_miss_m']:5d}  frame residual {x['frame_residual_m']:5d}", x.get("grid_offset_m", ""))
