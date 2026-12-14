#!/usr/bin/env python3
"""The current run's placements scored on the existing blind clicks (rule: docs/research/blind-pipeline-output.md).
  PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/placement/blind_pipeline.py
Run from the repo root. No network. Writes work/indochine-100k/blind-pipeline-output.json."""
import collections, json
from pathlib import Path
import numpy as np
import blind_561 as B
from vma_place import route_325 as RT

W = Path("work/indochine-100k")
RUN = Path("work/placement/runs/indochine-100k/2026-12-14-corpus-f")
MACHINE = {"automatic", "twin cell"}

def placed(edition):
    return {v["sheet"]: (n, v) for n, v in json.loads((RUN / f"indochine-100k-{edition}/routing.json").read_text())["placed"].items()}

def metres(at_lonlat, pairs):
    lat, lon = np.array([p["modern"] for p in pairs], float).T
    return B.metres(at_lonlat, lat, lon)

def second(v, pairs):
    body = {"features": [{"properties": {"resourceCoords": g["pixel"]}, "geometry": {"coordinates": g["lonlat"]}} for g in v["gcps"]],
            "transformation": {"type": "thinPlateSpline"}}
    return metres(B.warp({"body": body})([p["pixel"] for p in pairs]), pairs)

def first(S, shift):
    def miss(sid, pairs):
        f, _ = RT.place(S[sid]); assert f is not None
        at = f(np.array([p["pixel"] for p in pairs], float)) + shift
        modern = RT.bonne(np.array([[p["modern"][1], p["modern"][0]] for p in pairs], float))
        return np.hypot(*(modern - at).T)
    return miss

def summary(rows, left):
    if not rows: return dict(sheets=0)
    m = np.array([r["miss"] for r in rows]); k = len(m)
    rng = np.random.default_rng(561); boot = [np.median(rng.choice(m, k)) for _ in range(10000)]
    lo, hi = np.percentile(boot, [2.5, 97.5]); over = int((m > 600).sum())
    out = dict(sheets=k, points=sum(r["points"] for r in rows), median_m=round(float(np.median(m))), interval_m=[round(float(lo)), round(float(hi))],
               over_600=over, over_600_names=[r["name"] for r in rows if r["miss"] > 600],
               left=len(left), over_600_with_left=f"{over + len(left)} of {k + len(left)}")
    out["verdict"] = "no verdict: fewer than 25 sheets" if k < 25 else "pass" if (np.median(m) <= 300 and hi <= 400 and over <= 0.2 * k) else "fail"
    return out

def main():
    P1, P2 = placed("1st"), placed("2nd")
    S = RT.sheets()
    sources = {"2nd blind-561": ("2nd", "blind-561"), "1st harm-test": ("1st", "harm-test-325"), "1st grid-test": ("1st", "grid-test-325")}
    miss1 = first(S, np.array(RT.P["shift_m"]))
    out, clicked, allrows = {}, collections.defaultdict(set), collections.defaultdict(list)
    allleft = collections.defaultdict(list)
    for label, (ed, folder) in sources.items():
        P = P2 if ed == "2nd" else P1
        pts = json.loads((W / folder / "points.json").read_text())["sheets"]
        rows, left, routed = [], [], []
        for sid, v in pts.items():
            pairs = v["pairs"]
            if len(pairs) >= 2: clicked[ed].add(sid)
            if sid not in P:
                if len(pairs) >= 2: routed.append(v["name"])
                continue
            name, pv = P[sid]
            if len(pairs) < 2:
                if v.get("done"): left.append(name)
                continue
            e = second(pv, pairs) if ed == "2nd" else miss1(sid, pairs)
            rows.append(dict(name=name, sheet=sid, how=pv["how"], points=len(pairs), miss=round(float(np.median(e)), 1)))
        machine = [r for r in rows if r["how"] in MACHINE]
        mleft = [n for n in left if any(n == nm and pv["how"] in MACHINE for nm, pv in P.values())]
        out[label] = dict(machine=summary(machine, mleft), typed=summary([r for r in rows if r["how"] not in MACHINE], []),
                          clicked_but_sent_to_a_person_by_the_run=routed, rows=rows)
        allrows[ed] += machine
        allleft[ed] += mleft
    ids = [r["sheet"] for r in allrows["1st"]]; assert len(ids) == len(set(ids)), "the two 1st-edition samples overlap"
    out["1st both samples"] = dict(machine=summary(allrows["1st"], allleft["1st"]))
    cover = {}
    for ed, P in (("1st", P1), ("2nd", P2)):
        by = collections.defaultdict(lambda: [0, 0])
        for sid, (n, v) in P.items(): by[v["how"]][0] += 1; by[v["how"]][1] += sid in clicked[ed]
        cover[ed] = {k: dict(placed=a, with_a_blind_click=b) for k, (a, b) in by.items()}
    out["coverage"] = cover
    (W / "blind-pipeline-output.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    for k, v in out.items():
        print(k, json.dumps({a: b for a, b in v.items() if a != "rows"}, ensure_ascii=False))

if __name__ == "__main__":
    main()
