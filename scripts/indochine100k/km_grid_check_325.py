#!/usr/bin/env python3
"""1st edition (series 325): do the clicked frame corners, placed by the grade-line fit, land on the 2nd edition's
Bonne km grid (37.5 km east x 50 km north cells; projection as grid_cells_561.py, no false origin)?
Checks the print against itself (grade lines vs frame), not the ground. Writes km-grid-check.json."""
import json
from pathlib import Path
import numpy as np
from pyproj import Transformer

W = Path(__file__).resolve().parents[2] / "work/indochine-100k/place-61-325"
B = "+proj=bonne +lat_1=17.1 +lon_0=105.8372291667 +ellps=clrk80ign +units=m +no_defs"
F = Transformer.from_crs("+proj=longlat +ellps=clrk80ign +no_defs", B, always_xy=True)
P = json.loads((W / "points.json").read_text())["sheets"]
Fi = json.loads((W / "fit.json").read_text())
rows, off = [], []
for sid, rec in P.items():
    fr, f = rec.get("frame", {}), Fi.get(sid, {})
    if len(fr) < 4 or "affine" not in f or not f["status"].startswith(("pass", "unchecked")):
        continue
    A = np.array(f["affine"])
    cs = {}
    for c in ["top left", "top right", "bottom right", "bottom left"]:
        x, y = F.transform(*(np.array([*fr[c], 1]) @ A))
        x, y = x / 1000, y / 1000
        d = (x - 37.5 * round(x / 37.5), y - 50 * round(y / 50))
        cs[c] = dict(km=[round(x, 2), round(y, 2)], off_km=[round(d[0], 2), round(d[1], 2)])
        off.append(d)
    rows.append(dict(id=sid, name=f["name"], corners=cs, worst_km=max(max(abs(v) for v in c["off_km"]) for c in cs.values())))
o = np.abs(np.array(off))
res = dict(sheets=len(rows), corners=len(o), median_abs_off_m=[round(float(np.median(o[:, 0])) * 1000), round(float(np.median(o[:, 1])) * 1000)],
           corners_within_200m=int((o.max(1) <= 0.2).sum()), off_grid=[(r["name"], r["worst_km"]) for r in rows if r["worst_km"] > 0.2], rows=rows)
(W / "km-grid-check.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
print({k: v for k, v in res.items() if k != "rows"})
