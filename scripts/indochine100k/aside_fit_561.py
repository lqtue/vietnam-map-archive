"""Apply the rule in docs/research/terrain-coast-561.md ('Set-aside sheets') to the round-2 hand points. Report only:
writes <worktree>/work/indochine-100k/aside-fit-561.json, changes no sheet file.
Run from the main checkout root:  python3 <worktree>/scripts/indochine100k/aside_fit_561.py [points.json]"""
import hashlib, json, math, sys
from pathlib import Path
import numpy as np
W = Path(__file__).resolve().parents[2] / "work/indochine-100k"
L = json.loads((W / "aside-561.json").read_text())
SX, SY = L["scan_m_per_px"]

def fit(pairs):
    """pairs: [{pixel: [x, y], modern: [lat, lon]}] -> checks and the shift-only placement (metres = scale * pixel + offset)."""
    px = np.array([p["pixel"] for p in pairs], float); ll = np.array([p["modern"] for p in pairs], float)
    mx, my = 111320 * math.cos(math.radians(ll[:, 0].mean())), 110574
    X, Y = ll[:, 1] * mx, ll[:, 0] * my
    b = np.polyfit(px[:, 0], X, 1)[0]; d = -np.polyfit(px[:, 1], Y, 1)[0]
    o = np.c_[X - SX * px[:, 0], Y + SY * px[:, 1]]
    miss = [float(np.linalg.norm(o[i] - np.median(np.delete(o, i, 0), axis=0))) for i in range(len(o))]
    scale_ok = abs(b / SX - 1) <= 0.03 and abs(d / SY - 1) <= 0.03
    miss_ok = float(np.median(miss)) <= 500 and max(miss) <= 1000
    return {"pairs": len(pairs), "fitted_m_per_px": [round(float(b), 3), round(float(d), 3)], "scale_ok": bool(scale_ok),
            "miss_m": [round(x) for x in miss], "miss_ok": bool(miss_ok), "ok": bool(scale_ok and miss_ok),
            "offset_m": [float(v) for v in np.median(o, axis=0)], "m_per_deg": [mx, my]}

if __name__ == "__main__":
    src = Path(sys.argv[1] if len(sys.argv) > 1 else "work/indochine-100k/approve-561-points.json")
    P = json.loads(src.read_text()); rows = []
    for s in L["click"]:
        q = [p for p in P.get(s["sheet"], {}).get("pairs", []) if p.get("round") == 2]
        if len(q) < 4:
            rows.append({**s, "pairs": len(q), "result": "not enough points"}); continue
        r = fit(q); d = json.loads(Path(f"work/indochine-100k/{s['sheet']}.json").read_text()); (ox, oy), (mx, my) = r["offset_m"], r["m_per_deg"]
        if r["ok"]:      # frame corners in the new placement, [lon, lat]
            r["wgs84"] = {c: [round((SX * x + ox) / mx, 6), round((oy - SY * y) / my, 6)] for c, (x, y) in d["corners"].items()}
        rows.append({**s, **r, "result": "fitted" if r["ok"] else "no verdict, needs a look"})
    out = {"points_file": src.name, "points_sha256": hashlib.sha256(src.read_bytes()).hexdigest(),
           "counts": {k: sum(r["result"] == k for r in rows) for k in ("fitted", "no verdict, needs a look", "not enough points")}, "rows": rows}
    (W / "aside-fit-561.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(json.dumps(out["counts"]))
    for r in rows:
        if r["result"] != "not enough points": print(f"{r['name']:24s} {r['result']:26s} scale {r['fitted_m_per_px']} miss {r['miss_m']}")
