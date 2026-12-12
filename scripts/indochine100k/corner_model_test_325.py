"""Corner finder v2: score the frozen model once on the test sheets (rule: docs/research/corner-finder2-325.md).
Decline rule (amended 12 Dec after the blind look): answer when the 4 cuts agree within 3 px (spread <= 3).
Usage: python corner_model_test_325.py <colab-dir with labels.json/img> [check|test]"""
import json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image
mode = sys.argv[2]
sys.argv = sys.argv[:2]
import corner_model_325 as M
import torch
D = Path(__file__).resolve().parents[2] / "work/indochine-100k/corner-audit-325"
SPREAD = 3.0
model = M.UNet(); model.load_state_dict(torch.load(D / "model-v2/model.pt", map_location="cpu")); model.eval()
audit = json.load(open(D / "audit.json"))
dev_sids = {f.split("_")[0] for f in M.LAB}

def flip(a, c):
    if c in ("NE", "SE"): a = a[:, ::-1]
    if c in ("SW", "SE"): a = a[::-1, :]
    return np.ascontiguousarray(a)

def fl(c, x, y):  # same map both ways (600 px window)
    if c in ("NE", "SE"): x = 599 - x
    if c in ("SW", "SE"): y = 599 - y
    return x, y

rows = []
for r in audit:
    sid, c = r["sid"], r["c"]
    name = f"{sid}_{c}"
    o = json.load(open(D / f"crops/{name}.json"))
    lx, ly = fl(c, r["live"][0] - o[0], r["live"][1] - o[1])
    if mode == "check":
        if f"{name}.jpg" in M.LAB:
            L = M.LAB[f"{name}.jpg"]; rows.append(math.hypot(L["x"] - lx, L["y"] - ly))
        continue
    if sid in dev_sids and mode != "all": continue
    img = flip(np.asarray(Image.open(D / f"crops/{name}.png").convert("RGB")), c)
    x, y, sp, ht = M.predict(model, img)
    if mode == "all":
        wx, wy = fl(c, x, y)
        rows.append(dict(r, ok=sp <= SPREAD, new=[o[0] + wx, o[1] + wy], spread=sp, height=ht,
                         d_px=math.hypot(x - lx, y - ly), why="" if sp <= SPREAD else f"spread {sp:.1f} px > {SPREAD}",
                         finder="v2 model (frozen 511c6ebe)", in_training=sid in dev_sids))
        continue
    rows.append(dict(sheet=sid, name=r["name"], c=c, x=x, y=y, live=[lx, ly], spread=sp, height=ht,
                     err=math.hypot(x - lx, y - ly), answered=sp <= SPREAD))
if mode == "check":
    print("dev labels vs audit live: n", len(rows), "max diff px", round(max(rows), 3)); sys.exit()
if mode == "all":
    json.dump(rows, open(D / "model-v2/corners-all.json", "w"), indent=1)
    print("corners", len(rows), "answered", sum(r["ok"] for r in rows)); sys.exit()
ans = [r for r in rows if r["answered"]]
over = [r for r in ans if r["err"] > 12]
res = dict(corners=len(rows), sheets=len({r["sheet"] for r in rows}), answered=len(ans),
           coverage=len(ans) / len(rows), over12=len(over),
           median=float(np.median([r["err"] for r in ans])) if ans else None,
           over12_list=[(r["name"], r["c"], round(r["err"], 1)) for r in over])
json.dump(dict(result=res, rows=rows), open(D / "model-v2/test.json", "w"), indent=1)
print(json.dumps(res, indent=1, ensure_ascii=False))
