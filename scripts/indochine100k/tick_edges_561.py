"""Where do a sheet's own printed longitude ticks put its left and right neatlines? Compare with the stored placement.
For every 0.1-grade meridian inside the sheet, on the top and bottom edges: predict the tick's pixel from the stored
corners and grades, read a small window of the scan, find the tick (the short stroke just outside the neatline), then fit
grade = k * x + b per edge and evaluate it at the corner pixels. No label is read: the stored placement is far closer
than 0.1 grade. An edge is rejected with fewer than 3 ticks or any fit residual over 5 px.
Run from the main checkout root:  VMA_TILES_R2=1 work/ocr/.venv/bin/python <worktree>/scripts/indochine100k/tick_edges_561.py "Name" ...
Or --all: every sheet of correction-561-d-table.csv not yet in the output (resumes). A window with any missing tile is ignored.
Writes <worktree>/work/indochine-100k/tick-edges-561.json (merged by sheet id)."""
import csv, glob, json, math, os, socket, sys
from pathlib import Path
import numpy as np
W = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(W / "work/core"))
import urllib3.util.connection as _c; _c.allowed_gai_family = lambda: socket.AF_INET
from vma_core import iiif as T
assert os.environ.get("VMA_TILES_R2"), "set VMA_TILES_R2=1: read tiles.maparchive.vn, not the Worker host"
HALF, OUTW, INW, MAXRES = 60, 30, 20, 5.0
S, BYID = {}, {}
TILES = {"asked": 0, "bytes": 0}
_get = T._vma_get
def _count(url, *a, **k):
    assert url.startswith("https://tiles.maparchive.vn/"), url
    r = _get(url, *a, **k); TILES["asked"] += 1; TILES["bytes"] += len(r.content); return r
T._vma_get = _count
for f in glob.glob("work/indochine-100k/*-*-*-*-*.json"):
    d = json.load(open(f))
    if isinstance(d, dict) and "corners" in d and "grades" in d and "wgs84" in d: S[d["name"]] = BYID[d["id"]] = d
def tick_x(base, x, y, up):
    """Pixel x of the tick near (x, y); up=True: the tick sits above the neatline (top edge), else below."""
    x0, y0 = int(x) - HALF, int(y) - OUTW
    st = {}
    img = T.fetch_crop_level0(base, x0, y0, 2 * HALF, OUTW + INW, 2 * HALF, max_workers=4, stats=st)
    if st.get("coverage", 0) < 1.0: return None
    g = np.array(img.convert("L"), float)
    lo, hi = (OUTW - 15, OUTW + 16) if up else (OUTW - 15, OUTW + 16)
    ny = int(np.median([np.argmin(g[lo:hi, j]) + lo for j in range(g.shape[1])]))
    band = 255 - (g[ny - 14:ny - 4] if up else g[ny + 5:ny + 15])
    col = band.mean(0) - np.median(band.mean(0))
    if col.max() < 15: return None
    col[col < col.max() * 0.4] = 0
    j = int(np.argmax(col)); sl = slice(max(0, j - 4), j + 5)
    return float((np.arange(len(col))[sl] * col[sl]).sum() / col[sl].sum()) + x0
def sheet(d):
    base = f"https://iiif.maparchive.vn/iiif/{d['id']}"
    c, gW, gE = d["corners"], d["grades"]["NW"][0], d["grades"]["SE"][0]
    ticks = [t / 10 for t in range(math.ceil(gW * 10), math.floor(gE * 10) + 1)]
    out = {"sheet": d["id"], "name": d["name"]}
    for edge, a, b, up in (("top", "NW", "NE", True), ("bottom", "SW", "SE", False)):
        xs, gs = [], []
        for g in ticks:
            f = (g - gW) / (gE - gW)
            if not 0.015 < f < 0.985: continue           # too close to a corner to tell the tick from the frame
            x = c[a][0] + f * (c[b][0] - c[a][0]); y = c[a][1] + f * (c[b][1] - c[a][1])
            t = tick_x(base, x, y, up)
            if t is not None: xs.append(t); gs.append(g)
        if len(xs) < 3: out[edge] = {"ok": False, "ticks": len(xs)}; continue
        k, m = np.polyfit(xs, gs, 1); res = (np.array(gs) - (k * np.array(xs) + m)) / k
        L, R = k * c[a][0] + m, k * c[b][0] + m
        lat = d["wgs84"][a][1]; mpg = 0.9 * 111320 * math.cos(math.radians(lat))       # metres per grade of longitude
        out[edge] = {"ok": bool(np.abs(res).max() <= MAXRES), "ticks": len(xs), "max_residual_px": round(float(np.abs(res).max()), 1),
                     "left_grade": round(float(L), 5), "right_grade": round(float(R), 5),
                     "stored_minus_ticks_left_m": round(float((gW - L) * mpg)), "stored_minus_ticks_right_m": round(float((gE - R) * mpg))}
    return out
if __name__ == "__main__":
    path = W / "work/indochine-100k/tick-edges-561.json"
    done = json.loads(path.read_text()) if path.exists() else {}
    if sys.argv[1:] == ["--all"]:
        todo = [r["sheet"] for r in csv.DictReader((W / "work/indochine-100k/correction-561-d-table.csv").open())]
        todo = [i for i in todo if i not in done or "error" in done[i]]
    else:
        todo = [S[n]["id"] for n in sys.argv[1:]]
    for n, sid in enumerate(todo, 1):
        try: r = sheet(BYID[sid])
        except Exception as e: r = {"sheet": sid, "name": BYID.get(sid, {}).get("name"), "error": f"{type(e).__name__}: {e}"[:200]}
        done[sid] = r
        path.write_text(json.dumps(done, ensure_ascii=False, indent=1))
        print(n, "of", len(todo), r["name"], r.get("error") or {e: (r[e]["ok"], r[e]["ticks"]) for e in ("top", "bottom")}, TILES, flush=True)
