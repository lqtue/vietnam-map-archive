#!/usr/bin/env python3
"""Score step (a) (finder.json vs truth.json) and, if reads.json exists, step (b). Exact one-sided 95% Clopper-Pearson
upper bound on the wrong-accept rate over the 50 sheets.   python3 -I scripts/l7014_gates/score.py a|b"""
import json, math, sys
from pathlib import Path
import numpy as np
from scipy.stats import beta
W = Path("work/l7014-gates"); K = ("NW", "NE", "SE", "SW")
final = json.loads((W / "final.json").read_text())["final"]; T = json.loads((W / "truth.json").read_text())


def cp_upper(x, n, a=0.05):
    return 1.0 if x >= n else float(beta.ppf(1 - a, x + 1, n - x))


def pct(v, q): return float(np.percentile(v, q)) if len(v) else None


def score_a():
    F = json.loads((W / "finder.json").read_text())
    ans, errs_px, errs_m, rows, corner_ok, refusals = [], {k: [] for k in K}, {k: [] for k in K}, [], 0, []
    for s in final:
        f = F[s]
        if f["result"] is None:
            refusals.append((s, "no result (finder returned None)")); continue
        corner_ok += sum(f["corners"][k]["ok"] for k in K)
        if not (all(f["corners"][k]["ok"] for k in K) and f["quad_ok"]):
            refusals.append((s, "quad failed: " + f["why"] if not f["quad_ok"] else "edge gate")); continue
        mpp = T[s]["mpp"]
        e = {k: math.dist(f["corners"][k]["px"], T[s]["neatline_px"][k]) for k in K}
        rows.append({"sheet": s, "mpp": mpp, "err_px": e, "err_m": {k: e[k] * mpp for k in K}, "worst_m": max(e.values()) * mpp})
        for k in K: errs_px[k].append(e[k]); errs_m[k].append(e[k] * mpp)
    n = 50
    wa = lambda t: [r["sheet"] for r in rows if r["worst_m"] > t]
    allpx = [v for k in K for v in errs_px[k]]; allm = [v for k in K for v in errs_m[k]]
    out = {"answered": len(rows), "refused": len(refusals), "corner_level_ok": corner_ok, "corners_total": n * 4,
           "wrong_accept_50m": wa(50), "wrong_accept_25m": wa(25), "wrong_accept_85m": wa(85),
           "bound95_at_50m": cp_upper(len(wa(50)), n), "bound95_at_25m": cp_upper(len(wa(25)), n), "bound95_at_85m": cp_upper(len(wa(85)), n),
           "px_median_p90_max": [pct(allpx, 50), pct(allpx, 90), max(allpx) if allpx else None],
           "m_median_p90_max": [pct(allm, 50), pct(allm, 90), max(allm) if allm else None],
           "per_corner_px_median_p90_max": {k: [pct(errs_px[k], 50), pct(errs_px[k], 90), max(errs_px[k]) if errs_px[k] else None] for k in K},
           "refusal_reasons": {}, "rows": rows, "refusals": refusals}
    for _, r in refusals: out["refusal_reasons"][r.split(":")[0]] = out["refusal_reasons"].get(r.split(":")[0], 0) + 1
    out["passes"] = len(rows) >= 25 and len(wa(50)) <= 1
    (W / "score_a.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k not in ("rows", "refusals")}, indent=1))
    for r in sorted(rows, key=lambda r: -r["worst_m"])[:8]: print(r["sheet"], round(r["worst_m"], 1), {k: round(v, 1) for k, v in r["err_px"].items()})


def parse(txt):
    """Model JSON -> {'across': minutes|'unreadable'|'none', 'side': ...}; anything unparseable = unreadable."""
    import re
    try:
        j = json.loads(re.search(r"\{.*\}", txt, re.S).group(0))
    except Exception:
        return {"across": "unreadable", "side": "unreadable"}
    o = {}
    for k in ("across", "side"):
        v = j.get(k)
        if isinstance(v, dict):
            try: o[k] = float(v["deg"]) * 60 + float(v.get("min", 0)) + float(v.get("sec", 0) or 0) / 60
            except Exception: o[k] = "unreadable"
        else:
            o[k] = v if v in ("none", "unreadable") else "unreadable"
    return o


def score_b():
    key = json.loads((W / "crops-key.json").read_text()); R = json.loads((W / "reads.json").read_text())
    parsed = {o: parse(R[o]["text"]) if "text" in R[o] else {"across": "unreadable", "side": "unreadable"} for o in key}
    num = lambda v: isinstance(v, float)
    fab = [o for o, m in key.items() if m["kind"] == "control" and (num(parsed[o]["across"]) or num(parsed[o]["side"]))]
    by = {s: {} for s in final}
    for o, m in key.items():
        if m["kind"] == "corner": by[m["sheet"]][m["corner"]] = parsed[o]
    ans, wrong, wrong_vals, ref_unread, ref_lattice, corner_reads, corner_wrong = [], [], {}, 0, 0, 0, 0
    for s in final:
        c = by[s]; x = T[s]["xmp"]
        tru = {"NW": (x["ur_lat"], x["ll_long"]), "NE": (x["ur_lat"], x["ur_long"]), "SE": (x["ll_lat"], x["ur_long"]), "SW": (x["ll_lat"], x["ll_long"])}
        ok = all(num(c[k]["across"]) and num(c[k]["side"]) for k in K)
        corner_reads += sum(num(c[k]["across"]) and num(c[k]["side"]) for k in K)
        for k in K:
            if num(c[k]["across"]) and num(c[k]["side"]):
                corner_wrong += abs(c[k]["across"] - tru[k][1] * 60) > 0.01 or abs(c[k]["side"] - tru[k][0] * 60) > 0.01
        if not ok: ref_unread += 1; continue
        eq = lambda a, b: abs(a - b) <= 0.01
        lat = eq(c["NW"]["side"], c["NE"]["side"]) and eq(c["SW"]["side"], c["SE"]["side"]) and c["NW"]["side"] > c["SW"]["side"]
        lon = eq(c["NW"]["across"], c["SW"]["across"]) and eq(c["NE"]["across"], c["SE"]["across"]) and c["NE"]["across"] > c["NW"]["across"]
        if not (lat and lon): ref_lattice += 1; continue
        ans.append(s)
        if any(abs(c[k]["across"] - tru[k][1] * 60) > 0.01 or abs(c[k]["side"] - tru[k][0] * 60) > 0.01 for k in K): wrong.append(s)
    ti = sum(v.get("in", 0) for v in R.values()); to = sum(v.get("out", 0) for v in R.values())
    out = {"answered": len(ans), "refused": 50 - len(ans), "refused_unreadable": ref_unread, "refused_lattice": ref_lattice,
           "wrong_accepts": wrong, "bound95": cp_upper(len(wrong), 50), "corner_reads": corner_reads, "corner_wrong_reads": int(corner_wrong),
           "controls": 10, "fabrications": len(fab), "void": len(fab) >= 3, "tokens_in": ti, "tokens_out": to,
           "cost_usd": sum(v.get("cost", 0) for v in R.values()), "models": sorted({v.get("model", "?") for v in R.values()})}
    out["passes"] = (not out["void"]) and len(ans) >= 25 and len(wrong) <= 1
    (W / "score_b.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"a": score_a, "b": score_b}.get(sys.argv[1], lambda: None)()
