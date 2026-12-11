#!/usr/bin/env python3
"""Flagger, 2nd edition (development run). Rule: work/placement/PLAN-100k.md, amendments 1 and 2 (written before this ran).
Reads cached outputs only; writes work/indochine-100k/flag-561.json. Run from the vma-indochine root."""
import json, re, ast
from pathlib import Path
import numpy as np
from scipy.stats import beta

W = Path("work/indochine-100k")
def j(f): return json.loads((W / f).read_text())
up = lambda k, n: float(beta.ppf(.95, k + 1, n - k)) if k < n else 1.0   # exact one-sided 95% upper bound

trial = {s["sheet"]: s for s in j("grid-trial-561-refined.json")["sheets"]}
corners = j("corners-refined-all-561.json")
names = {sid: s["name"] for sid, s in trial.items()}

# signals
P = lambda d, k: np.array(d[k]["px"], float)
wid, hei, skew, declined = {}, {}, {}, {}
for sid, d in corners.items():
    wid[sid] = (np.linalg.norm(P(d, "NE") - P(d, "NW")) + np.linalg.norm(P(d, "SE") - P(d, "SW"))) / 2
    hei[sid] = (np.linalg.norm(P(d, "SW") - P(d, "NW")) + np.linalg.norm(P(d, "SE") - P(d, "NE"))) / 2
    skew[sid] = float(np.linalg.norm(P(d, "NW") + P(d, "SE") - P(d, "NE") - P(d, "SW")))
    declined[sid] = any(v["why"].startswith("none") for v in d.values())
mw, mh = np.median(list(wid.values())), np.median(list(hei.values()))
relief = {}
for f in sorted(W.glob("terrain-grid-561.part*.json")):
    for r in json.loads(f.read_text()):
        relief[r["sheet"]] = r
def s5(sid):
    r = relief.get(sid)
    if not r: return False
    return (not r["accepted"]) or np.hypot(r["east_m"] - 514, r["north_m"] + 27) > 250

sig = {}
for sid in corners:
    s = []
    if abs(wid[sid] / mw - 1) > .025 or abs(hei[sid] / mh - 1) > .025: s.append("S1 frame size")
    if skew[sid] > 12: s.append("S2 skew")
    if declined[sid]: s.append("S3 corner declined")
    if s5(sid): s.append("S5 relief")
    sig[sid] = s

# labels: needed a person
src = Path("scripts/indochine100k/grid_trial_561.py").read_text()
def lit(var):
    k = src.index(var + " =") ; k = src.index("=", k) + 1
    while src[k] == " ": k += 1
    o = src[k]; c = {"{": "}", "[": "]", "(": ")"}[o]; d = 0
    for n in range(k, len(src)):
        d += (src[n] == o) - (src[n] == c)
        if d == 0: return ast.literal_eval(src[k:n + 1])
label = {}
for var in ("CORNER_ERROR", "PRINTED_X", "SCAN_SIZE"):
    for nm in lit(var): label.setdefault(nm, []).append(var)
label.setdefault("Qui Nhon (E)", []).append("by name")
for pre in lit("MOVED"):
    for sid, nm in names.items():
        if sid.startswith(pre): label.setdefault(nm, []).append("MOVED (misfiled)")
rerun = j("automatic-rerun-561.json")["2_all_sheets"]
over50 = {nm: m for nm, m in rerun["list"]}
for nm in over50: label.setdefault(nm, []).append("auto vs published > 50 m")

flagged = {names[s] for s in sig if sig[s]}
lab = set(label) & set(names.values())
unl = set(names.values()) - lab
missed = sorted(lab - flagged)
false_flags = sorted(unl & flagged)
unflagged_bad = sorted(n for n in set(names.values()) - flagged if n in over50)
out = {
    "sheets": len(names), "flagged": len(flagged), "labelled": len(lab),
    "bar1_catches": {"caught": len(lab & flagged), "missed": len(missed), "miss_rate_upper95": round(up(len(missed), len(lab)), 3),
                     "missed_sheets": {n: label[n] for n in missed}, "verdict": "pass" if not missed else "FAIL"},
    "bar2_capability": {"false_flags": len(false_flags), "of_unlabelled": len(unl), "share": round(len(false_flags) / len(unl), 3),
                        "upper95": round(up(len(false_flags), len(unl)), 3), "verdict": "pass" if len(false_flags) <= .10 * len(unl) else "FAIL",
                        "false_flag_sheets": {n: sig[[s for s in names if names[s] == n][0]] for n in false_flags}},
    "bar3_correctness": {"unflagged": len(names) - len(flagged), "unflagged_over_50m": {n: over50[n] for n in unflagged_bad},
                         "verdict": "pass" if not unflagged_bad else "FAIL"},
    "signal_counts": {k: sum(k in v for v in sig.values()) for k in ("S1 frame size", "S2 skew", "S3 corner declined", "S5 relief")},
    "median_frame_px": [round(mw, 1), round(mh, 1)],
}
(W / "flag-561.json").write_text(json.dumps({**out, "per_sheet": {names[s]: v for s, v in sig.items()}}, indent=1, ensure_ascii=False))
print(json.dumps(out, indent=1, ensure_ascii=False))
