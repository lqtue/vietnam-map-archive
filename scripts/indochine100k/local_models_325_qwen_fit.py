"""Fit the Qwen check rule (m, g) on the series-561 calibration crops only; write qwen-mg.json BEFORE any 325 scoring.
Rule: accept v* = argmax_v lp_img(v) over the five candidates if lp_img(v*) - second-best >= m and lp_img(v*) - lp_blank(v*) >= g.
Grid: m in {0, .25, .5, 1, 1.5, 2, 3, 4}, g in {0, .25, .5, 1, 1.5, 2, 3}. Chosen: smallest m, then smallest g, with 0 false
accepts on calibration (labelled and no-label crops). Prints the whole grid."""
import json
import sys
import time

sys.path.insert(0, "/Users/airm1/Work/Projects/vma-indochine/scripts/indochine100k")
import local_models_325 as L  # noqa: E402

M_GRID = [0, .25, .5, 1, 1.5, 2, 3, 4]
G_GRID = [0, .25, .5, 1, 1.5, 2, 3]
raw = json.loads((L.OUT / "qwen-calib-raw.json").read_text())


def decide(r, m, g):
    lp = {float(k): v for k, v in r["img"].items()}
    order = sorted(lp, key=lambda v: -lp[v])
    top, second = order[0], order[1]
    gain = lp[top] - r["blank"][str(top)]
    if lp[top] - lp[second] >= m and gain >= g:
        return [top]
    return []


def tally(m, g):
    corr = fa = 0
    fa_crops = []
    for c, r in raw.items():
        A = decide(r, m, g)
        if r["label"] is None:
            if A:
                fa += 1; fa_crops.append(c)
            continue
        ok = any(abs(v - r["label"]) < L.TOL for v in A)
        wrong = [v for v in A if abs(v - r["label"]) >= L.TOL]
        corr += ok
        if wrong:
            fa += 1; fa_crops.append(c)
    return corr, fa, fa_crops


grid = {}
for m in M_GRID:
    for g in G_GRID:
        corr, fa, _ = tally(m, g)
        grid[f"m={m},g={g}"] = {"correct": corr, "false_accept_crops": fa}
ok = [(m, g) for m in M_GRID for g in G_GRID if grid[f"m={m},g={g}"]["false_accept_crops"] == 0]
choice = min(ok, key=lambda mg: (mg[0], mg[1])) if ok else None
n_lab = sum(r["label"] is not None for r in raw.values())
rec = {"fitted_at": time.strftime("%Y-%m-%d %H:%M:%S"), "calib_crops": len(raw), "calib_labelled": n_lab,
       "grid": grid, "m": choice[0] if choice else None, "g": choice[1] if choice else None,
       "rule": "accept argmax (of 5) if top-second >= m and top-blank >= g"}
(L.OUT / "qwen-mg.json").write_text(json.dumps(rec, indent=1))
print("calib: crops", len(raw), "labelled", n_lab)
for k, v in grid.items():
    if v["false_accept_crops"] <= 1:
        print(f"{k:16s} correct {v['correct']}/{n_lab}  FA crops {v['false_accept_crops']}")
print("CHOSEN m, g =", choice, "(no 0-FA point)" if not choice else "")
