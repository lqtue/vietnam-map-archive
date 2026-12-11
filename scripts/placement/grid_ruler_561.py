#!/usr/bin/env python3
"""S6 grid ruler (PLAN-100k.md amendment 3): the sheet's printed 1 km grid lines measure its frame.
In each cached corner window: a dark-magenta mask (grid ink), projected inside the map along each axis; the period of
that projection (autocorrelation peak, 80-160 px) is px per km. Per sheet: median over windows per axis.
Frame in km = mean frame side (refined corners) / px per km. Writes work/indochine-100k/grid-ruler-561.json."""
import json, numpy as np
from pathlib import Path
from PIL import Image
W = Path("work/indochine-100k")
WIN = Path("/Users/airm1/Work/Projects/vietnam-map-archive/work/indochine-100k/corner-refine-561")
C = json.loads((W / "corners-refined-all-561.json").read_text())
names = {s["sheet"]: s["name"] for s in json.loads((W / "grid-trial-561-refined.json").read_text())["sheets"]}
LO, HI, M = 80, 160, 15

def period(p):
    p = p - p.mean()
    if len(p) < 2 * HI or not p.any(): return None, 0
    ac = np.correlate(p, p, "full")[len(p) - 1:]; ac = ac / ac[0]
    lag = LO + int(np.argmax(ac[LO:HI]))
    if lag in (LO, HI - 1): return None, 0
    y0, y1, y2 = ac[lag - 1], ac[lag], ac[lag + 1]          # sub-pixel peak
    return lag + 0.5 * (y0 - y2) / (y0 - 2 * y1 + y2), float(y1)

def window(sid, c):
    p = WIN / f"{sid}_{c}.png"
    if not p.exists(): return {}
    a = np.asarray(Image.open(p).convert("RGB")).astype(int); R, G, B = a[..., 0], a[..., 1], a[..., 2]
    ink = ((np.minimum(R, B) - G) > 6) & (a.mean(2) < 200)
    x0, y0 = json.loads((WIN / f"{sid}_{c}.json").read_text())
    cx, cy = (np.array(C[sid][c]["px"]) - [x0, y0]).astype(int)
    xs = slice(0, max(cx - M, 0)) if "E" in c else slice(cx + M, 600)
    ys = slice(cy + M, 600) if "N" in c else slice(0, max(cy - M, 0))
    inside = ink[ys, xs].astype(float)
    if inside.size == 0: return {}
    out = {}
    for ax, prof in (("x", inside.mean(0)), ("y", inside.mean(1))):
        prof = np.convolve(prof, np.ones(3) / 3, "same")
        pk = [i for i in range(1, len(prof) - 1) if prof[i] > 0.3 and prof[i] >= prof[i - 1] and prof[i] >= prof[i + 1]]
        merged = []
        for i in pk:
            if merged and i - merged[-1][-1] <= 6: merged[-1].append(i)
            else: merged.append([i])
        lines = [float(np.mean(g)) for g in merged]
        gaps = [b - a for a, b in zip(lines, lines[1:]) if LO <= b - a <= HI]
        if gaps: out[ax] = (gaps, lines)
    return out

rows = {}
for sid, d in C.items():
    got = {"x": [], "y": []}
    for c in ("NW", "NE", "SW", "SE"):
        for ax, (gaps, lines) in window(sid, c).items(): got[ax] += gaps
    P = lambda k: np.array(d[k]["px"], float)
    wpx = (np.linalg.norm(P("NE") - P("NW")) + np.linalg.norm(P("SE") - P("SW"))) / 2
    hpx = (np.linalg.norm(P("SW") - P("NW")) + np.linalg.norm(P("SE") - P("NE"))) / 2
    r = {"gaps_x": [round(g, 1) for g in got["x"]], "gaps_y": [round(g, 1) for g in got["y"]]}
    if len(got["x"]) >= 2 and np.ptp(got["x"]) < 0.1 * np.median(got["x"]): r["ppk_x"] = float(np.median(got["x"])); r["width_km"] = round(wpx / r["ppk_x"], 3)
    if len(got["y"]) >= 2 and np.ptp(got["y"]) < 0.1 * np.median(got["y"]): r["ppk_y"] = float(np.median(got["y"])); r["height_km"] = round(hpx / r["ppk_y"], 3)
    rows[names[sid]] = r
(W / "grid-ruler-561.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False))
w = np.array([r["width_km"] for r in rows.values() if "width_km" in r]); h = np.array([r["height_km"] for r in rows.values() if "height_km" in r])
print("width measured", len(w), "median", np.median(w).round(3), "p5/p95", np.percentile(w, [5, 95]).round(3))
print("height measured", len(h), "median", np.median(h).round(3), "p5/p95", np.percentile(h, [5, 95]).round(3))
print("Cam Pha ouest (W)", rows["Cam Pha ouest (W)"])
