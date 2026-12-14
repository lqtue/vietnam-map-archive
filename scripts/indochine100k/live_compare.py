"""How far is each live 1:100k sheet from the run the blind tests scored? Reads work/indochine-100k/live-compare/live.json
(live_read_both.mjs). No network. Development, not a test.
  PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/indochine100k/live_compare.py
Run from the vma-indochine root."""
import collections, json
import numpy as np
import blind_561 as B
import blind_mixed as M
from vma_place import route_325 as RT

L = json.loads((M.ROOT / "live-compare/live.json").read_text())
S = RT.sheets(); shift = np.array(RT.P["shift_m"])
trial = {t["sheet"]: t for t in json.loads((M.ROOT / "grid-trial-561-refined.json").read_text())["sheets"]}

def grid(corners):
    u, v = np.meshgrid([.05, .5, .95], [.05, .5, .95]); nw, ne, se, sw = corners
    return np.array([nw * (1 - a) * (1 - b) + ne * a * (1 - b) + se * a * b + sw * (1 - a) * b for a, b in zip(u.ravel(), v.ravel())])

out, odd = [], collections.Counter()
for ed in ("1st", "2nd"):
    placed = M.placed(ed); E = L[ed]
    for row in E["rows"]:
        sid = row["id"]; ann = E["ann"].get(sid)
        rec = dict(ed=ed, sheet=sid, name=row["name"], status=row["status"])
        if sid not in placed: out.append(dict(rec, cls="not placed by the run")); continue
        if ed == "1st":
            f, _ = RT.place(S[sid]); r = S[sid]["rect"]
            base = f(np.array([[0, 0], [1000, 0], [0, 1000]], float)); A = np.c_[base[1] - base[0], base[2] - base[0]] / 1000
            px = grid([np.linalg.solve(A, np.array(r[k]) - base[0]) for k in ("NW", "NE", "SE", "SW")])
            run = f(px) + shift
        else:
            c = trial[sid]["corners"]; g = placed[sid][1]["gcps"]
            px = grid([np.array(c[k], float) for k in ("NW", "NE", "SE", "SW")])
            body = dict(body=dict(features=[dict(properties=dict(resourceCoords=x["pixel"]), geometry=dict(coordinates=x["lonlat"])) for x in g],
                                  transformation=dict(type="thinPlateSpline")))
            run = RT.bonne(B.warp(body)(px))
        try: live = RT.bonne(B.warp(ann)(px))
        except Exception as e:
            odd[repr(e)[:80]] += 1; out.append(dict(rec, cls="live placement unreadable")); continue
        d = live - run; dist = np.hypot(*d.T); m = float(dist.max())
        out.append(dict(rec, cls="within 50 m" if m <= 50 else "50-100 m" if m <= 100 else "100-600 m" if m <= 600 else "over 600 m",
                        max_m=round(m), median_m=round(float(np.median(dist))), east_m=round(float(np.median(d[:, 0]))), north_m=round(float(np.median(d[:, 1])))))

(M.ROOT / "live-compare/compare.json").write_text(json.dumps(dict(read_at=L["read_at"], rows=out), indent=1, ensure_ascii=False))
print("read at", L["read_at"], "| unreadable:", dict(odd))
for ed in ("1st", "2nd"):
    R = [r for r in out if r["ed"] == ed]
    print(ed, "live rows", len(R), dict(collections.Counter(r["status"] for r in R)))
    print("   ", dict(collections.Counter(r["cls"] for r in R)))
    c = [r for r in R if "max_m" in r]
    print("    median sheet difference", round(float(np.median([r["median_m"] for r in c]))), "m | median offset east", round(float(np.median([r["east_m"] for r in c]))), "north", round(float(np.median([r["north_m"] for r in c]))))
    for r in sorted(c, key=lambda r: -r["max_m"])[:12]:
        if r["max_m"] > 100: print(f"      {r['max_m']:7} m  east {r['east_m']:6} north {r['north_m']:6}  {r['name']}  [{r['status']}]")
    print("    not placed by the run, by status:", dict(collections.Counter(r["status"] for r in R if r["cls"] == "not placed by the run")))
