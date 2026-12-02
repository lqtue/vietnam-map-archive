"""Exploratory: local models on the series-325 label crops (tick reader v3 is the baseline).

Shared by every method. No torch here, so it runs in either venv (work/ocr/.venv-train or .venv-local-vlm).

Crop set = the 200 labelled crops of tick-whole-guard.md (stage-1 latitude 84 + longitude lon-v2 116) and their
no-label crops. Crops marked "cut" are left out (same as the docs). Labels are Claude's/Tuệ's hand labels, read
after the crops were seen: this is not a blind test, these crops were used for the v3 gates.

Universe per crop U = {target-0.2 .. target+0.2 (5 values)} + {label} + {every label on the same axis in the set}.
A method gives the set A of values it accepts from U (free readers give one parsed value, so A has at most one value).
  correct        = label in A                      (labelled crops)
  false accept   = A contains any value != label   (labelled crops), or any value at all (no-label crops)
  off-target     = label differs from the expected tick by >= 0.015 (5 crops, reported separately)
Bound: one-sided 95% Clopper-Pearson upper bound on the false-accept rate, beta.ppf(0.95, k+1, n-k).
"""
import json
import re
from pathlib import Path

from scipy.stats import beta

MAIN = Path("/Users/airm1/Work/Projects/vietnam-map-archive/work/indochine-100k")
WT = Path("/Users/airm1/Work/Projects/vma-indochine/work/indochine-100k")
OUT = MAIN / "local-models-325"
CROPDIR = {"stage1": MAIN / "tick-325-blind/crops", "lonv2": MAIN / "tick-325-lon-v2/crops"}
READS = {"stage1": MAIN / "tick-325-blind/reads-v3.json", "lonv2": MAIN / "tick-325-lon-v2/reads-v3.json"}
TOL = 0.015


def crop_set():
    """List of dicts: set, crop (file name), path, axis, target, label (None = no label), i."""
    rows = []
    s1 = json.loads((WT / "tick-labels-325-stage1-checked.json").read_text())
    lv = json.loads((WT / "tick-labels-325-lon-v2-claude.json").read_text())
    for name, src in (("stage1", [o for o in s1 if o["axis"] == "latitude"]), ("lonv2", lv)):
        for o in src:
            if o.get("status") == "cut":
                continue
            rows.append({"set": name, "crop": o["crop"], "path": str(CROPDIR[name] / o["crop"]), "axis": o["axis"],
                         "target": round(float(o["target"]), 1), "label": None if o["label"] is None else round(float(o["label"]), 1),
                         "i": o.get("i", o.get("crop"))})
    return rows


def universe(rows):
    """Add U (sorted list of candidate values) to each row. Pool is per axis, over the whole set."""
    pool = {ax: sorted({r["label"] for r in rows if r["axis"] == ax and r["label"] is not None}) for ax in ("latitude", "longitude")}
    for r in rows:
        t = r["target"]
        u = {round(t + d, 1) for d in (-0.2, -0.1, 0.0, 0.1, 0.2)} | set(pool[r["axis"]])
        if r["label"] is not None:
            u.add(r["label"])
        r["U"] = sorted(u)
    return rows


def score(rows, accepted):
    """accepted: crop -> list of accepted values (subset of U). Returns the table row plus per-crop outcomes."""
    lab = [r for r in rows if r["label"] is not None]
    nol = [r for r in rows if r["label"] is None]
    per = {}
    correct = fa_crops = 0
    for r in lab:
        A = list(accepted.get(r["crop"], []))  # no filter: a free reader can accept a value outside U
        ok = any(abs(v - r["label"]) < TOL for v in A)
        wrong = [v for v in A if abs(v - r["label"]) >= TOL]
        correct += ok
        fa_crops += bool(wrong)
        per[r["crop"]] = {"label": r["label"], "accepted": A, "correct": ok, "false_accept": bool(wrong)}
    nol_fa = 0
    for r in nol:
        A = accepted.get(r["crop"], [])
        hit = bool(A)
        nol_fa += hit
        per[r["crop"]] = {"label": None, "accepted": A, "false_accept": hit}
    n, fa_all = len(lab), fa_crops + nol_fa
    return {"labelled": n, "correct": correct, "fa_labelled": fa_crops, "no_label": len(nol), "fa_no_label": nol_fa,
            "scored": n + len(nol), "fa_crops": fa_all,
            "fa_bound95": beta.ppf(0.95, fa_all + 1, (n + len(nol)) - fa_all),
            "off_target": sum(1 for r in lab if abs(r["label"] - r["target"]) >= TOL)}, per


def parse_grade(text):
    """Strict parser (spec): digits + G (also g, ᴳ) + optional ',NN' (NN = hundredths). Anything else: None."""
    t = text.strip().replace("ᴳ", "G").replace("g", "G").replace("'", "").replace("’", "").replace("′", "")
    m = re.fullmatch(r"(\d{1,3})G(?:,(\d{1,2}))?", t.replace(" ", ""))
    if not m:
        return None
    frac = int(m.group(2)) / 100 if m.group(2) else 0.0
    return round(int(m.group(1)) + frac, 2)


def free_values(pieces):
    """Free read over several text pieces (one per box): the set of values that parse. Accept only if exactly one."""
    vals = {v for v in (parse_grade(t) for t in pieces) if v is not None}
    return sorted(vals)


def cp(k, n):
    return beta.ppf(0.95, k + 1, n - k)


if __name__ == "__main__":
    rows = universe(crop_set())
    n_lab = sum(r["label"] is not None for r in rows)
    print("crops", len(rows), "labelled", n_lab, "no-label", len(rows) - n_lab,
          "by set", {s: sum(r["set"] == s for r in rows) for s in CROPDIR})
    print("off-target", sum(1 for r in rows if r["label"] is not None and abs(r["label"] - r["target"]) >= TOL))
