"""Odd 1st-edition frames from the sheet number + twin (rule: docs/research/odd-frames-number-325.md).
  PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/indochine100k/odd_frames_number_325.py
Run from the vma-indochine root."""
import json
import twin_check_325 as TC
from odd_frames_twin_325 import NAMES, F, CX, CY, norm
from vma_place import route_325 as RT
W = TC.W; OUT = W / "odd-frames-number-325.json"

def main():
    trial = json.loads((W / "grid-trial-561-refined.json").read_text())["sheets"]
    ref = json.loads((TC.REPO / "work/placement/runs/indochine-100k/2026-12-14-ref-2nd/routing.json").read_text())
    placed2 = {v["sheet"] for v in ref["placed"].values()}
    hints = json.loads((W / "number-cell-325.json").read_text())["result"]["odd_hints"]
    S = {v["name"]: (sid, v) for sid, v in RT.sheets().items()}
    TC.CANDS = [(0, 0)]; M = TC.mosaic(); out = {}
    for n in NAMES:
        sid, s = S[n]; key = norm(n)
        named = [(t["frame_km"][0] - 700, t["frame_km"][3] - 1000) for t in trial
                 if t["sheet"] in placed2 and (norm(t["name"]) == key or (len(key) > 3 and key in norm(t["name"])))]
        numbered = [(x + dx, y) for x, y in hints.get(n, {}).get("predictions", []) for dx in (0, 37.5)]
        prior = numbered + named
        if not prior: out[n] = dict(verdict="silent", why="no prior"); print(n, "silent: no prior", flush=True); continue
        cells = sorted({(round(x / 37.5) + dx, round(y / 50) + dy) for x, y in prior for dx in range(-2, 3) for dy in (-1, 0, 1)})
        sc = {}
        for ci, cj in cells:
            x0, y1 = ci * CX, cj * CY
            rect = {"NW": (x0, y1), "NE": (x0 + CX, y1), "SE": (x0 + CX, y1 - CY), "SW": (x0, y1 - CY)}
            r = TC.fit_sheet(sid, dict(s, rect=rect), M)
            sc[f"{ci},{cj}"] = None if not r else r["cands"]["0,0"]["score"]
        got = {k: v for k, v in sc.items() if v is not None}
        best = max(got, key=got.get) if got else None
        others = [v for k, v in got.items() if k != best]
        ok = best is not None and got[best] >= F and len(others) >= 5 and all(got[best] > v for v in others)
        out[n] = dict(prior=prior, scores=sc, best=best, verdict="answer" if ok else "silent")
        print(n, out[n]["verdict"], best, got.get(best), len(others), flush=True)
    # scoring, after every answer is fixed: the typed frame
    tally = dict(right=0, wrong=0, silent=0, plants=0)
    for n, r in out.items():
        s = S[n][1]; assert "typed" in s["frame_source"], (n, s["frame_source"])
        x0, y1 = s["rect"]["NW"]; r["truth"] = f"{round(x0 / CX)},{round(y1 / CY)}"
        r["truth_score"] = r.get("scores", {}).get(r["truth"])
        k = "silent" if r["verdict"] == "silent" else "right" if r["best"] == r["truth"] else "wrong"
        r["result"] = k; tally[k] += 1
        tally["plants"] += sum(v is not None for c, v in r.get("scores", {}).items() if c != r["truth"])
    OUT.write_text(json.dumps(dict(tally=tally, sheets=out), indent=1, ensure_ascii=False))
    print(tally)
    for n, r in out.items(): print(f"  {n:18} {r['result']:7} truth {r['truth']} score {r['truth_score']} best {r.get('best')} {r.get('scores', {}).get(r.get('best'))}")

if __name__ == "__main__":
    main()
