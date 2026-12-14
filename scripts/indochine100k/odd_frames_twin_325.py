"""Odd 1st-edition frames by name + twin (rule: docs/research/odd-frames-twin-325.md).
  PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/indochine100k/odd_frames_twin_325.py
Run from the vma-indochine root."""
import json, re, unicodedata
import twin_check_325 as TC
from vma_place import route_325 as RT
W = TC.W; OUT = W / "odd-frames-twin-325.json"
NAMES = ['Cua - Sot', 'Hon-Gio', 'Ban-Poung', 'Tuy -Hoa', 'Cap Pak - Loung', 'Poulo-Gambir', 'Savannakhet', 'Ha-Lang',
         'Keng-Kabao', 'Van Trinh', 'Hon -Vat', 'Ma-Li-Po']
F = 0.0788; CX, CY = 37500.0, 50000.0

def norm(n):
    n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower()
    n = re.sub(r"\((w|e)\)|ouest|est\b", "", n); return re.sub(r"[^a-z]", "", n)

def main():
    trial = json.loads((W / "grid-trial-561-refined.json").read_text())["sheets"]
    ref = json.loads((TC.REPO / "work/placement/runs/indochine-100k/2026-12-14-ref-2nd/routing.json").read_text())
    placed2 = {v["sheet"] for v in ref["placed"].values()}
    S = {v["name"]: (sid, v) for sid, v in RT.sheets().items()}
    TC.CANDS = [(0, 0)]; M = TC.mosaic(); out = {}
    for n in NAMES:
        sid, s = S[n]; key = norm(n)
        prior = [(t["frame_km"][0] - 700, t["frame_km"][3] - 1000) for t in trial
                 if t["sheet"] in placed2 and (norm(t["name"]) == key or (len(key) > 3 and key in norm(t["name"])))]
        if not prior: out[n] = dict(verdict="silent", why="no name match"); continue
        cells = sorted({(round(x / 37.5) + dx, round(y / 50) + dy) for x, y in prior for dx in range(-2, 3) for dy in (-1, 0, 1)})
        sc = {}
        for ci, cj in cells:
            x0, y1 = ci * CX, cj * CY
            rect = {"NW": (x0, y1), "NE": (x0 + CX, y1), "SE": (x0 + CX, y1 - CY), "SW": (x0, y1 - CY)}
            s2 = dict(s, rect=rect)
            r = TC.fit_sheet(sid, s2, M) if hasattr(TC, "fit_sheet") else None
            # fit_sheet scores 9 offsets around the frame; keep only the frame itself (0,0)
            sc[f"{ci},{cj}"] = None if not r else r["cands"]["0,0"]["score"]
        got = {k: v for k, v in sc.items() if v is not None}
        best = max(got, key=got.get) if got else None
        others = [v for k, v in got.items() if k != best]
        ok = best is not None and got[best] >= F and len(others) >= 5 and all(got[best] > v for v in others)
        out[n] = dict(prior=prior, scores=sc, best=best, verdict="answer" if ok else "silent")
        print(n, out[n]["verdict"], best, got.get(best), len(others), flush=True)
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False))

if __name__ == "__main__":
    main()
