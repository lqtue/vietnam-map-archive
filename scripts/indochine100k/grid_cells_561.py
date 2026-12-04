"""Step 1 of docs/research/terrain-coast-561.md ('Grid placement'): do the stored sheets fall on one Bonne cell lattice?
Run from the main checkout root with a Python that has pyproj:  python3 <worktree>/scripts/indochine100k/grid_cells_561.py
Writes <worktree>/work/indochine-100k/grid-cells-561.json. Report only."""
import csv, json, math
from pathlib import Path
import numpy as np
from pyproj import Transformer
W = Path(__file__).resolve().parents[2] / "work/indochine-100k"
PARIS, GRADE = 2.3372291667, 0.9
BONNE = f"+proj=bonne +lat_1=17.1 +lon_0={115 * GRADE + PARIS} +x_0=700000 +y_0=1000000 +ellps=clrk80ign +units=m +no_defs"
FWD = Transformer.from_crs("+proj=longlat +ellps=clrk80ign +no_defs", BONNE, always_xy=True)
CW, CH, X0 = 37.5, 50.0, 25.0

def cell(d):
    (w, n), (e, s) = d["grades"]["NW"], d["grades"]["SE"]
    lon, lat = (w + e) / 2 * GRADE + PARIS, (n + s) / 2 * GRADE
    x, y = (v / 1000 for v in FWD.transform(lon, lat))
    wk = (e - w) * GRADE * 111.32 * math.cos(math.radians(lat)); hk = (n - s) * GRADE * 110.7
    k, m = round((x - X0 - CW / 2) / CW), round((y - CH / 2) / CH)
    return {"width_km": round(wk, 2), "height_km": round(hk, 2), "standard_size": bool(abs(wk / CW - 1) <= 0.02 and abs(hk / CH - 1) <= 0.02),
            "centre_off_km": [round(x - (X0 + CW * k + CW / 2), 3), round(y - (CH * m + CH / 2), 3)],
            "x_left": X0 + CW * k, "y_bottom": CH * m}

if __name__ == "__main__":
    ids = [r["sheet"] for r in csv.DictReader((W / "correction-561-d-table.csv").open())]
    rows = []
    for i in ids:
        d = json.loads(Path(f"work/indochine-100k/{i}.json").read_text()); c = cell(d)
        c.update(sheet=i, name=d["name"], on_lattice=bool(max(abs(v) for v in c["centre_off_km"]) <= 1.0))
        rows.append(c)
    std = [r for r in rows if r["standard_size"]]
    off = np.array([r["centre_off_km"] for r in std])
    out = {"sheets": len(rows), "standard_size": len(std), "standard_and_on_lattice": sum(r["on_lattice"] for r in std),
           "centre_off_median_km": np.median(off, 0).round(3).tolist(), "centre_off_abs_p50_p95_max_km": np.percentile(np.abs(off), [50, 95, 100], axis=0).round(3).tolist(),
           "failing": [r["name"] for r in rows if not (r["standard_size"] and r["on_lattice"])], "rows": rows}
    (W / "grid-cells-561.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k not in ("rows", "failing")}))
    print(len(out["failing"]), "failing:", ", ".join(out["failing"]))
