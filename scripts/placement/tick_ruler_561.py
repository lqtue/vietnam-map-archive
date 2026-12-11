#!/usr/bin/env python3
"""Frame width from the border ticks (flagger signal S10). Automatic corners only (corners-refined-all-561.json); no
stored or hand placement is read. For the top and bottom edges: fetch a strip along the frame line (tile host only),
find the frame line, find the short tick strokes on its outer side, and measure their spacing in px.
Output per edge: tick x positions and spacing. Ratio = frame width px / spacing px. Calibration and flagging are done
by the caller. Run from the vma-indochine root: VMA_TILES_R2=1 python3 <this> [names...|--all]
Writes work/indochine-100k/tick-ruler-561.json (resumes)."""
import json, os, sys, socket
from pathlib import Path
import numpy as np
import urllib3.util.connection as cn
cn.allowed_gai_family = lambda: socket.AF_INET
sys.path.insert(0, "work/ocr/scripts")
assert os.environ.get("VMA_TILES_R2") == "1"
import iiif_tiles as T
from vma_core import iiif as V
count = [0]; get = V._vma_get
def only_r2(u, *a, **k):
    assert u.startswith("https://tiles.maparchive.vn/"), u; count[0] += 1; return get(u, *a, **k)
V._vma_get = only_r2
IDS = json.loads(Path("/private/tmp/claude-501/s/783858484331/scratchpad/margin-all.json").read_text())
K = json.loads(Path("work/indochine-100k/corners-refined-all-561.json").read_text())
OUT = Path("work/indochine-100k/tick-ruler-561.json")
res = json.loads(OUT.read_text()) if OUT.exists() else {}
OUTSIDE, INSIDE, PADX = 60, 30, 150

def edge(base, a, b, top):
    """a, b: left and right corner px of the edge. Returns dict(ticks=[x...], spacing) in scan px, or a reason."""
    x0 = int(min(a[0], b[0])) - PADX; x1 = int(max(a[0], b[0])) + PADX
    yc = (a[1] + b[1]) / 2; y0 = int(yc) - (OUTSIDE + 40 if top else INSIDE + 40)
    hgt = OUTSIDE + INSIDE + 80
    im = np.asarray(T.fetch_crop_level0(base, x0, y0, x1 - x0, hgt, x1 - x0, max_workers=4).convert("L"), float)
    # straighten: the frame line may slope; work in bands of 300 px
    dark = im < np.median(im) - 55
    tick_cols = np.zeros(im.shape[1])
    for s in range(0, im.shape[1], 300):
        band = dark[:, s:s + 300]
        rows = band.mean(1)
        ln = int(np.argmax(rows))                                     # the frame line row in this band
        if rows[ln] < .25: continue
        r0, r1 = (ln - 11, ln - 3) if top else (ln + 3, ln + 11)      # just outside the frame line
        if r0 < 0 or r1 > im.shape[0]: continue
        tick_cols[s:s + 300] = band[r0:r1].mean(0)
    hit = tick_cols >= .7
    # cluster columns into strokes
    xs, cur = [], []
    for i, h in enumerate(hit):
        if h: cur.append(i)
        elif cur: xs.append(cur); cur = []
    if cur: xs.append(cur)
    strokes = [x0 + float(np.mean(c)) for c in xs if 1 <= len(c) <= 8]
    lo, hi = min(a[0], b[0]) + 40, max(a[0], b[0]) - 40              # drop the corners themselves
    strokes = [x for x in strokes if lo < x < hi]
    strokes = sorted(strokes)
    iso = [x for i, x in enumerate(strokes) if all(abs(x - y) > 20 for j, y in enumerate(strokes) if j != i)]
    W_ = abs(b[0] - a[0]); lo_s, hi_s = .18 * W_, .36 * W_                # expected tick spacing: about 0.26 of the width
    best = None
    for i in range(len(iso)):
        for j in range(i + 1, len(iso)):
            for k in (1, 2, 3, 4):
                sp = (iso[j] - iso[i]) / k
                if not lo_s <= sp <= hi_s: continue
                on = [x for x in iso if abs((x - iso[i]) / sp - round((x - iso[i]) / sp)) * sp <= 3]
                if best is None or len(on) > len(best[1]): best = (sp, on)
    if not best or len(best[1]) < 3: return {"ticks": iso, "spacing": None, "why": "no lattice of 3 or more isolated ticks"}
    on = best[1]; m = np.round((np.array(on) - on[0]) / best[0])
    sp = float(np.polyfit(m, on, 1)[0])                                  # least-squares spacing over the lattice ticks
    return {"ticks": on, "spacing": sp, "n_ticks": len(on), "noise": len(iso) - len(on)}

names = list(IDS) if sys.argv[1:] == ["--all"] else sys.argv[1:]
for nm in names:
    sid = IDS.get(nm)
    if nm in res or sid not in K: continue
    q = {k: v["px"] for k, v in K[sid].items()}; base = "https://iiif.maparchive.vn/iiif/" + sid
    try:
        r = {"top": edge(base, q["NW"], q["NE"], True), "bottom": edge(base, q["SW"], q["SE"], False),
             "width_px": [float(np.hypot(*np.subtract(q["NE"], q["NW"]))), float(np.hypot(*np.subtract(q["SE"], q["SW"])))]}
    except Exception as e:
        r = {"error": repr(e)}
    res[nm] = r; OUT.write_text(json.dumps(res, indent=1, ensure_ascii=False))
    t, b = r.get("top", {}), r.get("bottom", {})
    print(nm, "top", t.get("spacing"), len(t.get("ticks", [])), "bottom", b.get("spacing"), len(b.get("ticks", [])), "requests so far", count[0], flush=True)
