"""The river check as a second opinion on each blind click (rule: docs/research/river-check.md, "Click audit").
  PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/indochine100k/click_audit.py
Run from the vma-indochine root. Local data only."""
import json
import numpy as np
from scipy import ndimage as ndi
from scipy.signal import fftconvolve
import river_check as RC

M, B, RT, R, CELL = RC.M, RC.B, RC.RT, RC.R, RC.CELL
ST = json.loads((RC.W / "score.json").read_text())["result"]["settings"]
HALF = int(6000 / CELL)                                  # half of the 12 km square, in cells

def match(a, inside, sub):
    """RC.windows' match for one window: the sheet's offset (east, north) in metres, or None."""
    if inside.mean() < .5 or (a > .03).sum() < 300 or (sub > .02).sum() < 1500: return None
    a = np.where(inside, a - a[inside].mean(), 0).astype(np.float32)
    num = fftconvolve(sub, a[::-1, ::-1], mode="valid"); one = np.ones_like(a)
    s1 = fftconvolve(sub, one, mode="valid"); s2 = fftconvolve(sub * sub, one, mode="valid")
    c = num / (np.sqrt(np.clip(s2 - s1 * s1 / a.size, 1e-6, None)) * np.sqrt((a * a).sum()) + 1e-9)
    py, px = np.unravel_index(c.argmax(), c.shape); yy, xx = np.mgrid[0:c.shape[0], 0:c.shape[1]]
    far = np.hypot(yy - py, xx - px) * CELL > 300
    if c[py, px] <= 0 or c[py, px] < ST["clear"] * c[far].max(): return None
    return np.array([(R - px) * CELL, (py - R) * CELL])

def main():
    L = json.loads((M.ROOT / "live-compare/live.json").read_text()); seen = json.loads((M.ROOT / "live-compare/live-on-clicks.json").read_text())
    pts = {}
    for folder in ("blind-561", "harm-test-325", "grid-test-325", "blind-mixed", "blind-print"):
        for sid, v in json.loads((M.ROOT / folder / "points.json").read_text())["sheets"].items():
            if len(v["pairs"]) >= 2: pts[sid] = v["pairs"]
    pics = RC.pictures(); lines, box = RC.water(); rng = np.random.default_rng(12); rows = []
    for r in seen:
        sid = r["sheet"]
        if sid not in pics: continue
        ann = L[r["ed"]]["ann"][sid]; blue, inside, (x0, y1) = RC.on_ground(ann, pics[sid]); warp = B.warp(ann)
        fine = blue - ndi.gaussian_filter(blue, ST["detail"]); fine = np.where(inside, np.clip(fine, 0, None), 0).astype(np.float32)
        ref = ndi.gaussian_filter(RC.draw_lines(lines, box, (x0, y1), blue.shape), ST["blur"]); ny, nx = blue.shape
        for n, p in enumerate(pts[sid], 1):
            ours = RT.bonne(warp(np.array([p["pixel"]], float)))[0]; now = RT.bonne(np.array([[p["modern"][1], p["modern"][0]]]))[0]
            cx, cy = int((ours[0] - x0) / CELL), int((y1 - ours[1]) / CELL)
            ys, xs = slice(max(0, cy - HALF), min(ny, cy + HALF)), slice(max(0, cx - HALF), min(nx, cx + HALF))
            w = match(fine[ys, xs], inside[ys, xs], ref[ys.start:ys.stop + 2 * R, xs.start:xs.stop + 2 * R])
            v = ours - now; a = rng.uniform(0, 2 * np.pi)
            rows.append(dict(sheet=sid, name=r["name"], point=n, sheet_miss=r["live_miss_m"], miss=round(float(np.hypot(*v))),
                             local=None if w is None else round(float(np.hypot(*w))),
                             suspect=None if w is None else bool(np.hypot(*(v - w)) > 600),
                             planted=None if w is None else bool(np.hypot(*(v - w - 1500 * np.array([np.cos(a), np.sin(a)]))) > 600)))
    (RC.W / "click-audit.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False))
    ans = [r for r in rows if r["suspect"] is not None]; good = [r for r in ans if r["sheet_miss"] <= 300]
    print(f"points {len(rows)}, answered {len(ans)}, suspect {sum(r['suspect'] for r in ans)}")
    print(f"good sheets: {sum(r['suspect'] for r in good)} of {len(good)} answered points suspect (mark: at most 5%)")
    print(f"planted wrong clicks: {sum(r['planted'] for r in ans)} of {len(ans)} suspect (mark: at least 80%)")
    print("sheets over 600 m:")
    for sid in dict.fromkeys(r["sheet"] for r in rows if r["sheet_miss"] > 600):
        x = [r for r in rows if r["sheet"] == sid]; keep = [r["miss"] for r in x if not r["suspect"]]
        print(f"  {x[0]['name']:22} {x[0]['sheet_miss']:5} m | points {[r['miss'] for r in x]} local {[r['local'] for r in x]} suspect {[r['point'] for r in x if r['suspect']]} | without them {round(float(np.median(keep))) if keep else 'none left'}")

if __name__ == "__main__":
    main()
