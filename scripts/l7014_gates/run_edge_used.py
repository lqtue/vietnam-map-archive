#!/usr/bin/env python3
"""Whole-edge finder (frame_edges, docs/research/l7014-edge-fresh.md) on the 50 sheets already used. DESCRIPTION ONLY:
the finder was built and debugged on these sheets, so nothing scored here is a test. Raster only: nothing but the PDF
path is passed. Writes work/l7014-gates/finder-edge-used.json (git-ignored); finder.json and finder-centre.json are not touched.
  python3 -I scripts/l7014_gates/run_edge_used.py            # run
  python3 -I scripts/l7014_gates/run_edge_used.py describe   # compare with the GeoPDF NEATLINE and with finder-centre.json"""
import json, math, sys, time
from pathlib import Path
sys.path.insert(0, "scripts/l7014")
import l7014_neatline as N
W = Path("work/l7014-gates")
OUT = W / "finder-edge-used.json"
K = ("NW", "NE", "SE", "SW")


def run():
    out = {}
    for s in json.loads((W / "final.json").read_text())["final"]:
        t0 = time.time()
        try:
            out[s] = N.frame_edges(W / "pdf" / f"{s}.pdf")
        except Exception as e:  # a refusal, not a crash
            out[s] = {"ok": False, "why": [f"error: {e}"], "corners": {}}
        print(s, out[s]["ok"], out[s]["why"], round(time.time() - t0, 1), flush=True)
    OUT.write_text(json.dumps(out, indent=1))


def describe():
    import numpy as np
    R = json.loads(OUT.read_text()); T = json.loads((W / "truth.json").read_text()); C = json.loads((W / "finder-centre.json").read_text())
    bad = {s for s in R if "neatline_px" in T[s] and max(math.dist(T[s]["neatline_px"]["NW"], T[s]["neatline_px"]["NE"]) / max(1, math.dist(T[s]["neatline_px"]["SW"], T[s]["neatline_px"]["SE"])),
                                                       math.dist(T[s]["neatline_px"]["SW"], T[s]["neatline_px"]["SE"]) / max(1, math.dist(T[s]["neatline_px"]["NW"], T[s]["neatline_px"]["NE"]))) > 1.03
           or max(math.dist(T[s]["neatline_px"]["NW"], T[s]["neatline_px"]["SW"]) / max(1, math.dist(T[s]["neatline_px"]["NE"], T[s]["neatline_px"]["SE"])),
                  math.dist(T[s]["neatline_px"]["NE"], T[s]["neatline_px"]["SE"]) / max(1, math.dist(T[s]["neatline_px"]["NW"], T[s]["neatline_px"]["SW"]))) > 1.03}
    cen = [s for s, c in C.items() if c["result"] == "ok" and c["quad_ok"] and all(c["corners"][k]["ok"] and all(c["corners"][k]["centred"].values()) for k in K)]
    q = lambda v: {"n": len(v), "median": round(float(np.median(v)), 1), "p90": round(float(np.percentile(v, 90)), 1), "max": round(float(max(v)), 1)} if v else None
    de, dc, dce = [], [], []
    for s in R:
        if s in bad: continue
        for k in K:
            e = R[s]["corners"].get(k)
            f = R[s]["W"] / T[s]["W"] if R[s].get("W") else None
            if not f: continue
            tp = np.array(T[s]["neatline_px"][k]) * f; m = 0.0254 / 300 * 50000
            if e and e["ok"]: de.append(math.dist(e["px"], tp) * m)
            if s in cen:
                cp = np.array(C[s]["corners"][k]["px"]) * (R[s]["W"] / C[s]["W"]); dc.append(math.dist(cp, tp) * m)
                if e and e["ok"]: dce.append(math.dist(cp, e["px"]) * m)
    print("whole-edge answered sheets:", sum(r["ok"] for r in R.values()), "of", len(R), "; refused:", [s for s, r in R.items() if not r["ok"]])
    print("centre-corner answered sheets (4 corners ok, quad ok, every line centred):", len(cen), "of", len(C))
    print("sheets whose NEATLINE truth is itself bad (opposite sides differ > 3%), left out of the comparisons:", sorted(bad))
    print("whole-edge corner vs NEATLINE, m:", q(de), "; corners over 50 m:", sum(x > 50 for x in de))
    print("centre-corner (its answered sheets) vs NEATLINE, m:", q(dc), "; over 50 m:", sum(x > 50 for x in dc))
    print("whole-edge vs centre-corner, same corners, m:", q(dce))
    for side in "LRTB":
        v = [R[s]["lines"][side] for s in R if R[s].get("lines", {}).get(side, {}).get("share") is not None]
        print(side, "kept share min %.2f median %.2f; rms max %.2f px" % (min(x["share"] for x in v), np.median([x["share"] for x in v]), max(x["rms"] for x in v)))
    ch = [R[s]["checks"] for s in R if R[s].get("checks")]
    print("checks, observed over sheets with four lines: parallel max %.3f deg; square max %.3f deg; height err %.3f to %.3f; aspect %.3f to %.3f" % (
        max(max(c["parallel_h_deg"], c["parallel_v_deg"]) for c in ch), max(c["square_deg"] for c in ch), min(c["height_err"] for c in ch), max(c["height_err"] for c in ch),
        min(c["aspect"] for c in ch), max(c["aspect"] for c in ch)))


if __name__ == "__main__":
    describe() if sys.argv[1:] == ["describe"] else run()
