"""Are the refined frames clean four-sided shapes? Exploratory, found after the written corner checks passed.
For each frame, |NW + SE - NE - SW| in pixels (0 for a parallelogram), compared with Tue's hand-clicked frames
(corner rounds 1 and 2). Lists sheets to click by hand. Reads only; writes corner-shape-561.json.
Run from the main checkout root: python3 <this>"""
import json
from pathlib import Path
import numpy as np
W = Path(__file__).resolve().parents[2] / "work/indochine-100k"
M = Path("work/indochine-100k")
C4 = ("NW", "NE", "SE", "SW")
# Claude's own look (one reader) at all 130 corners that moved more than 12 px: sheets with a corner wrong or unclear
BY_EYE = {"Phsar Oudong (E)": "NW NE SW pushed into the margin", "Phsar Oudong (W)": "NW NE SE pushed into the margin",
          "Kompong-Cham (W)": "NW NE SW pushed into the margin", "Pa-Kha (E)": "NE moved off a good corner",
          "Paksane (W)": "SW unclear", "Savannakhet": "SE SW in the margin before and after",
          "Phu Diên Châu (E)": "SE SW in the margin before and after", "Lang Son (E)": "NE SE SW in the margin before and after",
          "Cam Pha ouest (W)": "NE SE in the margin before and after", "Sam-Neua (E)": "SE SW in the margin before and after",
          "Ha-Lang (W)": "SE unclear", "Luân Châu": "SE unclear"}

def skew(q):
    return float(np.linalg.norm(np.add(q["NW"], q["SE"]) - np.add(q["NE"], q["SW"])))

def sides(q):
    p = {c: np.array(q[c], float) for c in C4}
    return [(np.linalg.norm(p["NE"] - p["NW"]) + np.linalg.norm(p["SE"] - p["SW"])) / 2,
            (np.linalg.norm(p["SW"] - p["NW"]) + np.linalg.norm(p["SE"] - p["NE"])) / 2]

ref = {s: {c: v[c]["px"] for c in C4} for s, v in json.loads((W / "corners-refined-all-561.json").read_text()).items()}
trial = json.loads((W / "grid-trial-561.json").read_text())["sheets"]
stored = {t["sheet"]: json.loads((M / f"{t['sheet']}.json").read_text())["corners"] for t in trial}
clicked = []
for suf in ("", "-r2"):
    d = json.loads((W / f"corner-clicks-561{suf}-draw.json").read_text())
    a = json.loads((W / f"corner-clicks-561{suf}-answers.json").read_text())
    q = {}
    for w in d["windows"]:
        r = a.get(str(w["i"]))
        if r and r["status"] == "click" and not w.get("repeat"):
            q.setdefault(w["sheet"], {})[w["corner"]] = (w["x0"] + r["x"], w["y0"] + r["y"])
    clicked += [skew(c) for c in q.values() if len(c) == 4]
stat = lambda v: {"sheets": len(v), "median_px": round(float(np.median(v)), 1), "p90_px": round(float(np.percentile(v, 90)), 1),
                  "max_px": round(float(max(v)), 1), "over_12px": int(sum(x >= 12 for x in v))}
top = max(clicked)
name = {t["sheet"]: t["name"] for t in trial}
off_shape = {name[s]: round(skew(ref[s]), 1) for s in name if skew(ref[s]) > top}
std = [t["sheet"] for t in trial if t["rule"] == "standard cell"]
v = np.array([sides(ref[s]) for s in std]); dev = np.abs(v - np.median(v, axis=0))
off_side = [name[s] for s, x in zip(std, dev) if (x >= 20).any()]
todo = sorted(set(off_shape) | set(off_side) | set(BY_EYE))
out = {"skew": {"hand_clicked": stat(clicked), "stored": stat([skew(stored[s]) for s in name]), "refined": stat([skew(ref[s]) for s in name])},
       "refined_beyond_any_clicked_frame": off_shape, "standard_sheets_with_a_side_20px_off": sorted(off_side), "by_eye": BY_EYE, "to_click": todo}
(W / "corner-shape-561.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
print(json.dumps(out["skew"]), "| beyond clicked:", len(off_shape), "| side 20 px off:", len(off_side), "| by eye:", len(BY_EYE), "| to click:", len(todo))
