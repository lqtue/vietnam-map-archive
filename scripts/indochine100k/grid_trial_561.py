"""Trial placement of all 348 second-edition sheets from the printed Bonne grid. Writes files only; changes no sheet.
Rules: docs/research/terrain-coast-561.md ('Trial placement' and its amendment). Run from the main checkout root:
  python3 <worktree>/scripts/indochine100k/grid_trial_561.py
Writes <worktree>/work/indochine-100k/grid-trial-561.json (9 points per sheet) and grid-trial-test-561.json."""
import csv, json, math, sys
from pathlib import Path
import numpy as np
from pyproj import Transformer
HERE = Path(__file__).resolve(); sys.path.insert(0, str(HERE.parent))
import grid_place_561 as G
W = G.W
SHIFT = (514.0, -27.0)                          # east, north metres: pooled grid shift of the height witness
KX, KY = G.SX * 37.5 / 37.692, G.SY * 50 / 50.196        # grid metres per scan pixel, from the standard sheets
MERC = Transformer.from_crs("EPSG:4326", "EPSG:3857", always_xy=True)
TABLE = list(csv.DictReader((W / "correction-561-d-table.csv").open()))
ID = {r["sheet"][:8]: r["sheet"] for r in TABLE}

# filed in the wrong cell: printed cell (x_left, y_bottom)
MOVED = {"cd980a1a": (325.0, 1450.0), "5923ac6c": (700.0, 650.0), "5c06d0d8": (400.0, 600.0), "4d762955": (437.5, 600.0),
         "583fa8fd": (475.0, 600.0), "79ee184d": (512.5, 600.0), "efee6216": (962.5, 650.0)}
CORNER_ERROR = {"Lang Son (E)": ("W", "N"), "Ha-Lang (W)": ("W", "N"), "Sam-Neua (E)": ("W", "N"), "Savannakhet": (580.5, "N"),
                "Phu Diên Châu (E)": (662.5, "N"), "Quan-Ba (E)": ("E", "N"), "Vang Vieng (W)": ("E", "N"),
                "Svay-Rieng (E)": ("E", "N"), "Cam Pha ouest (W)": ("W", "N")}
PRINTED_X = {"Tourakom (W)": (305, 362.5), "Savannakhet": (580.5, 625), "Keng Kabao": (580, 625), "Ron (E)": (737.5, 790),
             "Söng Cau (E)": (1037.5, 1085), "Phu Diên Châu (E)": (662.5, 710.5), "Phnom Leach": (400, 475),
             "Poste du Lac": (925, 1000), "Kompong Som (W)": (395, 437.5)}
SCAN_SIZE = {"Mu Gia (E)", "Mu Gia (W)", "Ron (W)", "Mahaxay (E)", "Mahaxay (W)", "Plei Ku (W)", "Ya Li (E)", "Pak Hin Boun (E)",
             "Pak Hin Boun (W)", "Ban-Poung (E)", "Kompong-Cham (W)", "Phsar Oudong (W)", "Phsar Oudong (E)", "Tang Phloch (W)",
             "Tang Phloch (E)"}

def use_corners(corners, w_old, h_old, w_new, h_new):
    """Place from these corners instead of the sheet JSONs', keeping the scale derivation: the median standard
    sheet was w_old x h_old px with the stored corners and is w_new x h_new px with these."""
    global KX, KY
    base = G.sheet
    G.sheet = lambda i: {**base(i), "corners": corners[i]}
    KX, KY = KX * w_old / w_new, KY * h_old / h_new

ON_FRAME = set()                                 # sheets whose hand-clicked corners are on the printed frame
OWN_SHIFT = {}                                   # sheet -> (east, north) m, its own height fit instead of SHIFT

def rectangle(sid, name):
    """(x0, x1, y0, y1) km and the rule that set it."""
    if sid in ON_FRAME: return frame(sid, name, None), "corner finder off the frame: hand corners on the printed frame"
    d, c = G.sheet(sid), G.CELLS[sid]
    x0, y0 = MOVED.get(sid[:8], (c["x_left"], c["y_bottom"]))
    x1, y1 = x0 + 37.5, y0 + 50.0
    q = {k: np.array(v, float) for k, v in d["corners"].items()}
    w = np.linalg.norm(q["NE"] - q["NW"]) * KX / 1000; h = np.linalg.norm(q["SW"] - q["NW"]) * KY / 1000
    if name in SCAN_SIZE: return (x0, x1, y0, y1), "scan size: whole cell"
    if name in CORNER_ERROR:
        hx, hy = CORNER_ERROR[name]
        if hx == "W": a, b = x0, x0 + w
        elif hx == "E": a, b = x1 - w, x1
        else: a, b = hx, hx + w
        return (a, b, y1 - h, y1), "corner finder off the frame: scale kept"
    if name in PRINTED_X:
        a, b = PRINTED_X[name]
        return (a, b, y0, y1), "printed kilometres"
    if name == "Qui Nhon (E)": return (1037.5, 1085.0, y0, y1), "printed ticks"
    odd_w, odd_h = abs(w / 37.5 - 1) > 0.025, abs(h / 50 - 1) > 0.025
    if not odd_w and not odd_h: return (x0, x1, y0, y1), "moved to its printed cell" if sid[:8] in MOVED else "standard cell"
    off = c["centre_off_km"]
    if odd_w:
        if off[0] > 1: x1 = x0 + w
        else: x0 = x1 - w
    if odd_h:
        if off[1] > 1: y1 = y0 + h              # record centre north of the cell: extends north
        else: y0 = y1 - h                       # holds the north edge
    return (x0, x1, y0, y1), "long frame: side from the stored record"

def frame(sid, name, rect):
    """The printed map frame (x0, x1, y0, y1) km. Differs from `rect` only where the stored corners miss the frame."""
    if name not in CORNER_ERROR: return rect
    x0, y0 = G.CELLS[sid]["x_left"], G.CELLS[sid]["y_bottom"]
    a, b = PRINTED_X.get(name, (x0, x0 + 37.5))
    return a, b, y0, y0 + 50.0

def placement(sid, name):
    rect, why = rectangle(sid, name)
    M, res, scale = G.mapping(sid, rect)
    def f(px):
        km = np.c_[px, np.ones(len(px))] @ M
        lon, lat = G.INV.transform(km[:, 0], km[:, 1])
        e, n = OWN_SHIFT.get(sid, SHIFT)
        return np.c_[lon + e / (111320 * np.cos(np.radians(lat))), lat + n / 110574]
    return f, rect, why, res

def warp_gap(f, q):
    """Nine points (3 x 3) and an order-2 warp in web mercator. Largest ground gap (m) to the exact mapping."""
    P = np.array([q[k] for k in ("NW", "NE", "SE", "SW")], float)
    def inside(n):
        u, v = [x.ravel()[:, None] for x in np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n))]
        return (1 - u) * (1 - v) * P[0] + u * (1 - v) * P[1] + u * v * P[2] + (1 - u) * v * P[3]
    def basis(g):
        x, y = ((g - P.mean(0)) / 5000).T
        return np.c_[np.ones(len(g)), x, y, x * x, x * y, y * y]
    nine = inside(3); ll = f(nine)
    A = np.linalg.lstsq(basis(nine), np.c_[MERC.transform(ll[:, 0], ll[:, 1])], rcond=None)[0]
    g = inside(11); e = f(g); ex, ey = MERC.transform(e[:, 0], e[:, 1])
    fit = basis(g) @ A
    return float((np.hypot(fit[:, 0] - ex, fit[:, 1] - ey) * np.cos(np.radians(e[:, 1]))).max()), nine, ll

def overlaps(sheets):
    """Pairs of trial rectangles that cover each other by more than 0.5 km on both axes."""
    out = []
    for i, a in enumerate(sheets):
        for b in sheets[i + 1:]:
            ax0, ax1, ay0, ay1 = a["frame_km"]; bx0, bx1, by0, by1 = b["frame_km"]
            w, h = min(ax1, bx1) - max(ax0, bx0), min(ay1, by1) - max(ay0, by0)
            if w > 0.5 and h > 0.5: out.append([a["name"], b["name"], round(w, 1), round(h, 1)])
    return out

def hand_points():
    out, seen = {}, set()
    for f, keep in (("hand-points-561-2026-12-04-spread.json", lambda p: p.get("view") == "live"),
                    ("hand-points-561-2026-12-04.json", lambda p: p.get("view") == "live"),
                    ("hand-points-561-2026-12-05-round2.json", lambda p: p.get("round") == 2)):
        for sid, v in json.loads((W / f).read_text()).items():
            for p in v["pairs"]:
                k = (sid, tuple(p.get("pixel", ())))
                if "pixel" in p and keep(p) and k not in seen:
                    seen.add(k); out.setdefault(sid, []).append(p)
    return out

if __name__ == "__main__":
    sheets, cells = [], {}
    for r in TABLE:
        sid, name = r["sheet"], r["name"]
        f, rect, why, res = placement(sid, name)
        q = G.sheet(sid)["corners"]
        gap, nine, ll = warp_gap(f, q)
        sheets.append({"sheet": sid, "name": name, "rule": why, "provisional": why == "long frame: side from the stored record", "rect_km": [round(float(v), 2) for v in rect],
                       "frame_km": [round(float(v), 2) for v in frame(sid, name, rect)],
                       "transformation": {"type": "polynomial", "options": {"order": 2}},
                       "gcps": [{"pixel": [round(float(v)) for v in px], "lonlat": [round(float(a), 6) for a in p]}
                                for px, p in zip(nine, ll)], "warp_gap_m": round(gap, 1)})
        cells.setdefault((rect[0], rect[2]), []).append(name)
    (W / "grid-trial-561.json").write_text(json.dumps({"shift_m": SHIFT, "sheets": sheets}, ensure_ascii=False, indent=1))
    gaps = np.array([s["warp_gap_m"] for s in sheets])
    rules = {}
    for s in sheets: rules[s["rule"]] = rules.get(s["rule"], 0) + 1
    D = {r["sheet"]: (float(r["east_m"]), float(r["north_m"])) for r in TABLE}
    rows = []
    for sid, pairs in hand_points().items():
        name = next(r["name"] for r in TABLE if r["sheet"] == sid)
        f = placement(sid, name)[0]
        pred = f(np.array([p["pixel"] for p in pairs], float))
        m = np.array([p["modern"] for p in pairs])          # lat, lon
        trial = np.hypot((m[:, 1] - pred[:, 0]) * 111320 * np.cos(np.radians(m[:, 0])), (m[:, 0] - pred[:, 1]) * 110574)
        live = np.array([math.hypot(p["east_m"], p["north_m"]) for p in pairs])
        cd = np.array([math.hypot(p["east_m"] - D[sid][0], p["north_m"] - D[sid][1]) for p in pairs])
        rows.append({"sheet": sid, "name": name, "rule": placement(sid, name)[2], "points": len(pairs), "trial": trial, "live": live, "d": cd})
    pool = {k: np.concatenate([r[k] for r in rows]) for k in ("trial", "live", "d")}
    med = {k: round(float(np.median(v))) for k, v in pool.items()}
    test = {"sheets": len(rows), "points": int(len(pool["trial"])), "median_miss_m": med,
            "p75_miss_m": {k: round(float(np.percentile(v, 75))) for k, v in pool.items()},
            "sheet_median_better_than_d": int(sum(np.median(r["trial"]) < np.median(r["d"]) for r in rows)),
            "verdict": "pass" if med["trial"] < med["d"] else "fail",
            "by_set": {k: {"sheets": len(sel), "points": int(sum(r["points"] for r in sel)),
                           **{c: round(float(np.median(np.concatenate([r[c] for r in sel])))) for c in ("trial", "d", "live") if sel}}
                       for k, sel in (("standard_cell", [r for r in rows if r["rule"] == "standard cell"]),
                                      ("adjusted", [r for r in rows if r["rule"] != "standard cell"]),
                                      ("provisional", [r for r in rows if r["rule"] == "long frame: side from the stored record"]))},
            "neighbour_overlaps": overlaps(sheets),
            "rows": [{"name": r["name"], "rule": r["rule"], "points": r["points"], **{k: round(float(np.median(r[k]))) for k in ("trial", "live", "d")}} for r in rows]}
    (W / "grid-trial-test-561.json").write_text(json.dumps(test, ensure_ascii=False, indent=1))
    print("sheets", len(sheets), "warp gap m: median", round(float(np.median(gaps)), 1), "max", gaps.max(), "over 20 m", int((gaps > 20).sum()))
    print("rules", rules)
    print("cells with two sheets:", [v for v in cells.values() if len(v) > 1])
    print(json.dumps({k: v for k, v in test.items() if k != "rows"}))
    for x in sorted(test["rows"], key=lambda x: -x["trial"]): print(f"  {x['name']:22s} n{x['points']:2d} trial {x['trial']:6d}  D {x['d']:6d}  live {x['live']:6d}")
