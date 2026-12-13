"""Harm test (1st edition), rescored with the same shift on both sides (round-5 review, CRITICAL 1).
The registered score put the automatic placement on the 514 E / -27 N shift and the live one on its own 480 E / -26 N,
so part of the difference was the shift, not the placement. Here both use compare_shift_m (480, -26).
Writes work/indochine-100k/harm-test-325/score-matched.json. Run from the repo root."""
import json, sys
from pathlib import Path
import numpy as np
REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "work/placement")); from vma_place import route_325 as RT
from scipy.interpolate import LinearNDInterpolator
W = REPO / "work/indochine-100k/harm-test-325"
P = json.loads((W / "points.json").read_text()); S = RT.sheets(); sh = np.array(RT.P["compare_shift_m"])
TRAIN = set()
for f in ("train-data/labels.json", "val.json"):
    p = REPO / "work/indochine-100k/corner-audit-325/model-v2" / f
    if p.exists():
        d = json.loads(p.read_text()); TRAIN |= {x["sheet"] if isinstance(x, dict) else str(x).split("_")[0][:36] for x in (d if isinstance(d, list) else d.get("items", d.keys()))}
rows = []
for sid, v in P["sheets"].items():
    s = S[sid]; f, ok = RT.place(s); pix = np.array([q["pixel"] for q in v["pairs"]], float)
    if len(pix) < 2: continue
    modern = RT.bonne(np.array([[q["modern"][1], q["modern"][0]] for q in v["pairs"]]))
    e_live = np.hypot(*(modern - LinearNDInterpolator(s["px"], s["ground"])(pix)).T)
    e_auto = np.hypot(*(modern - (f(pix) + sh)).T)
    a, l = float(np.median(e_auto)), float(np.nanmedian(e_live))
    rows.append(dict(name=v["name"], n=len(pix), e_auto=round(a, 1), e_live=round(l, 1), diff=round(a - l, 1),
                     harm=a - l > 50 or a > 5000, finder_trained=sid in TRAIN))
def summ(rs):
    if not rs: return None
    return dict(sheets=len(rs), harmed=[r["name"] for r in rs if r["harm"]], median_auto=float(np.median([r["e_auto"] for r in rs])),
                median_live=float(np.median([r["e_live"] for r in rs])), median_paired_diff=float(np.median([r["diff"] for r in rs])),
                largest=max(rs, key=lambda r: r["diff"])["name"], largest_diff=max(r["diff"] for r in rs))
out = dict(shift_both=list(sh), all=summ(rows), finder_not_trained=summ([r for r in rows if not r["finder_trained"]]),
           finder_trained=summ([r for r in rows if r["finder_trained"]]), train_ids_found=len(TRAIN), sheets=rows)
(W / "score-matched.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
print(json.dumps({k: v for k, v in out.items() if k != "sheets"}, indent=1, ensure_ascii=False))
