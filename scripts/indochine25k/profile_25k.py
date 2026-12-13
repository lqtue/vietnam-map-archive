"""1:25k as the third style: frozen 1st-edition parts (rule: docs/research/profile-25k.md).
  <train venv python> scripts/indochine25k/profile_25k.py corners
Run from the vma-indochine root."""
import json, sys
from pathlib import Path
import numpy as np
REPO = Path(__file__).resolve().parents[2]
W = REPO / "work/indochine-25k"; O = W / "profile"; W1 = REPO / "work/indochine-100k"
sys.path.insert(0, str(REPO / "scripts/indochine100k"))

def corners():
    """Finder v2 frozen. The 480 px window is padded with white to 600 px on its far side (the model's cut clamps to
    600 px); coordinates are unchanged. Centre = window centre."""
    import torch
    from PIL import Image
    sys.argv = [sys.argv[0], str(W1 / "corner-audit-325/model-v2/train-data")]
    import corner_model_325 as M
    model = M.UNet(); model.load_state_dict(torch.load(W1 / "corner-audit-325/model-v2/model.pt", map_location="cpu")); model.eval()
    def flip(a, c):
        if c in ("NE", "SE"): a = a[:, ::-1]
        if c in ("SW", "SE"): a = a[::-1, :]
        return np.ascontiguousarray(a)
    def fl(c, x, y, n=480):
        if c in ("NE", "SE"): x = n - 1 - x
        if c in ("SW", "SE"): y = n - 1 - y
        return x, y
    out = []
    for w in json.loads((W / "corner-windows.json").read_text())["windows"]:
        c = w["corner"]
        a = flip(np.asarray(Image.open(W / "corner-crops" / f"{w['i']}.png").convert("RGB")), c)
        pad = np.full((600, 600, 3), 255, np.uint8); pad[:a.shape[0], :a.shape[1]] = a
        x, y, sp, ht = M.predict(model, pad, centre=(240, 240))
        ux, uy = fl(c, x, y, a.shape[1] if c in ("NE", "SE") else 480)
        if c in ("SW", "SE"): uy = a.shape[0] - 1 - y
        out.append(dict(w, found=[w["x0"] + ux, w["y0"] + uy], spread=sp, height=ht, answered=sp <= 3.0))
    (O / "corners.json").write_text(json.dumps(out, indent=1)); print("corners", len(out), "answered", sum(r["answered"] for r in out))

def score_corners():
    truth = json.loads((W / "frames-checked.json").read_text())
    rows = json.loads((O / "corners.json").read_text()); d = []
    for r in rows:
        t = truth[r["sheet"]][r["corner"]]
        r["err_px"] = float(np.hypot(r["found"][0] - t[0], r["found"][1] - t[1]))
    ans = [r for r in rows if r["answered"]]
    over = [r for r in ans if r["err_px"] > 12]
    from scipy.stats import beta
    k, n = len(over), len(ans)
    bound = float(beta.ppf(.95, k + 1, n - k)) if n else 1.0
    med = float(np.median([r["err_px"] for r in ans])) if ans else None
    res = dict(corners=len(rows), answered=n, coverage=round(n / len(rows), 3), over12=k, over12_bound=round(bound, 3),
               median_px=None if med is None else round(med, 2),
               p90_px=round(float(np.percentile([r["err_px"] for r in ans], 90)), 1) if ans else None,
               all_err_median=round(float(np.median([r["err_px"] for r in rows])), 1),
               over12_list=[(r["slug"], r["corner"], round(r["err_px"], 1)) for r in over])
    res["verdict"] = "pass" if res["coverage"] >= .8 and k / max(1, n) <= .02 and (med or 99) <= 4 else "FAIL"
    print(json.dumps(res, indent=1)); (O / "t1.json").write_text(json.dumps(res, indent=1))

if __name__ == "__main__":
    {"corners": corners, "t1": score_corners}[sys.argv[1]]()
