#!/usr/bin/env python3
"""Flagger run 2, 2nd edition (development). Rule: work/placement/PLAN-100k.md, "Flagger run 2" (committed before
running). Reads cached outputs only; writes work/indochine-100k/flag2-561.json. Run from the vma-indochine root."""
import json, re, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.stats import beta
sys.path.insert(0, str(Path(__file__).parent))
from diagram_glyphs import glyphs
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    import flag_561 as F1                               # labels, names, corners, relief (run-1 code, unchanged; reruns run 1 identically)

W = Path("work/indochine-100k"); j = F1.j; up = F1.up
names, corners, label, over50 = F1.names, F1.corners, F1.label, F1.over50
sizes = j("publish-561-sizes.json")
cell3 = j("margin-cell3-561.json")["sheets"]
ruler = j("grid-ruler-561.json") if (W / "grid-ruler-561.json").exists() else {}
reads = j("diagram-box-reads-561.json")
MR = j("margin-reads-561.json")
s = open("scripts/placement/margin_read_561.py").read(); h = {"re": re}
exec(s[s.index("PAT = re.compile"):s.index("for name, sid in ids.items():")], h)
IDS = json.loads(Path("/private/tmp/claude-501/s/783858484331/scratchpad/margin-all.json").read_text())
DIAG = Path("/Users/airm1/Work/Projects/vietnam-map-archive/work/indochine-100k/diagrams-561")

def s6(sid):
    r = ruler.get(sid) or ruler.get(names[sid])
    if not r or r.get("width_km") is None: return False
    return abs(r["width_km"] - 37.5) > .2 or (r.get("height_km") is not None and abs(r["height_km"] - 50) > .2)

def s8(sid):
    if sid not in sizes: return False
    w, hh = sizes[sid]
    return any(min(v["px"][0], v["px"][1], w - v["px"][0], hh - v["px"][1]) < 40 for v in corners[sid].values())

def s9(nm):
    t = h["parse"](MR.get(nm, {}).get("lines", []))
    if not t or t.get("half"): return False
    if any(x.strip().lower() in ("ouest", "est") for x in MR.get(nm, {}).get("lines", [])): return False
    own = [b for b in reads.get(nm, []) if abs(b["dc"]) < .3 and abs(b["dr"]) < .3]
    if not own or nm not in IDS: return False
    a = np.asarray(Image.open(DIAG / f"{IDS[nm]}.jpg").convert("RGB")); x0, y0, x1, y1 = own[0]["bbox"]
    return glyphs(a[y0 + 2:y1 - 2, x0 + 2:x1 - 2])["lines"] == 1

sig, warn = {}, {}
for sid in corners:
    nm = names[sid]; st = []
    if F1.declined[sid]: st.append("S3 corner declined")
    if s6(sid): st.append("S6 grid ruler")
    c = cell3.get(nm)
    if c and c.get("mismatch"): st.append("S7 catalogue mismatch")
    if s8(sid): st.append("S8 scan cut")
    if s9(nm): st.append("S9 whole sheet")
    sig[sid] = st; warn[sid] = ["S5 relief"] if F1.s5(sid) else []

flagged = {names[s] for s in sig if sig[s]}
lab = set(label) & set(names.values()); unl = set(names.values()) - lab
missed = sorted(lab - flagged); false_flags = sorted(unl & flagged)
unflagged = set(names.values()) - flagged
bad50 = sorted(n for n in unflagged if n in over50)
out = {
    "sheets": len(names), "flagged": len(flagged), "labelled": len(lab),
    "bar1_catches": {"caught": len(lab & flagged), "missed": len(missed), "miss_rate_upper95": round(up(len(missed), len(lab)), 3),
                     "missed_sheets": {n: label[n] for n in missed}, "verdict": "pass" if not missed else "FAIL"},
    "bar2_capability": {"false_flags": len(false_flags), "of_unlabelled": len(unl), "share": round(len(false_flags) / len(unl), 3),
                        "upper95": round(up(len(false_flags), len(unl)), 3), "verdict": "pass" if len(false_flags) <= .10 * len(unl) else "FAIL",
                        "false_flag_sheets": {n: sig[[s for s in names if names[s] == n][0]] for n in false_flags}},
    "bar3_correctness": {"unflagged": len(unflagged), "unflagged_over_50m": {n: over50[n] for n in bad50},
                         "verdict": "pass" if not bad50 else "FAIL"},
    "signal_counts": {k: sum(k in v for v in sig.values()) for k in ("S3 corner declined", "S6 grid ruler", "S7 catalogue mismatch", "S8 scan cut", "S9 whole sheet")},
    "warnings_S5_relief": sum(bool(v) for v in warn.values()),
}
(W / "flag2-561.json").write_text(json.dumps({**out, "per_sheet": {names[s]: {"stop": sig[s], "warn": warn[s]} for s in sig}}, indent=1, ensure_ascii=False))
print(json.dumps(out, indent=1, ensure_ascii=False))
