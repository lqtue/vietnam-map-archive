"""Which cell does a doubtful sheet belong to? The height fit of grid_terrain_561.py at the stored cell and at the cell
its printed ticks point to. Run from the main checkout root. Writes <worktree>/work/indochine-100k/grid-faults-561.json."""
import json, sys, glob
from pathlib import Path
HERE = Path(__file__).resolve(); sys.path.insert(0, str(HERE.parent))
import grid_terrain_561 as R
G = R.G
CASES = {"329da7e0": ("Phu Diên Châu (W)", (625.0, 1200.0), (625.0, 1100.0)), "cd980a1a": ("Ban Khana (W)", (362.5, 1450.0), (325.0, 1450.0)),
         "5c06d0d8": ("Kralanh (W)", (475.0, 600.0), (400.0, 600.0)), "5923ac6c": ("Khong (W)", (625.0, 650.0), (700.0, 650.0)),
         "4d762955": ("Kralanh (E)", (512.5, 600.0), (437.5, 600.0)), "583fa8fd": ("Banteai Srei (W)", (400.0, 600.0), (475.0, 600.0)),
         "79ee184d": ("Banteai Srei (E)", (437.5, 600.0), (512.5, 600.0)), "efee6216": ("Plei Ku (E), filed Ya Li (E)", (887.5, 650.0), (962.5, 650.0))}
out = []
for short, (name, stored, printed) in CASES.items():
    sid = Path(glob.glob(f"work/indochine-100k/{short}*.json")[0]).stem
    for which, (x, y) in (("stored record", stored), ("printed ticks", printed)):
        G.rectangle = lambda i, n, odd, x=x, y=y: (x, x + 37.5, y, y + 50.0)
        r = R.fit_sheet(sid)
        out.append({"name": name, "sheet": sid, "cell": [x, y], "from": which, **{k: r[k] for k in ("ncc", "null_max", "accepted", "east_m", "north_m")}})
        print(out[-1]["name"], which, (x, y), "ncc", r["ncc"], "null", r["null_max"], "shift", r["east_m"], r["north_m"], flush=True)
(G.W / "grid-faults-561.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
