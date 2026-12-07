#!/usr/bin/env python3
"""1st edition (series 325): snap v3's corners to the centre of the frame lines. Rule: docs/research/place-61-325.md
('Snap to the line'). Each corner: x from the vertical line, y from the horizontal line, each read from a dark profile
6-30 px along the line into the sheet; at most 3 px; a faint line leaves that coordinate as it was.

    python3 frame_snap_325.py check    # writes snap-check2.json (amended cap)
    python3 frame_snap_325.py apply    # found.json -> found-snapped.json    # v3 dev (leave one out, 51) + v3 test (9 answered): distance to clicks, before/after"""
import json, sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
MAXMOVE, ALONG, FAINT = 3, (6, 31), 25.0
# direction into the sheet along the vertical line (y step) and along the horizontal line (x step)
DIR = {"top left": (1, 1), "top right": (1, -1), "bottom right": (-1, -1), "bottom left": (-1, 1)}


def _centre(profile):
    """profile over offsets -6..6; returns the sub-pixel offset of the line within +-MAXMOVE, or None if faint."""
    off = np.arange(-6, 7)
    inside = np.abs(off) <= MAXMOVE
    k = np.argmax(np.where(inside, profile, -np.inf))
    if profile[k] - np.median(profile) < FAINT:
        return None
    lo, hi = max(k - 1, 0), min(k + 2, len(off))
    w = profile[lo:hi] - profile.min()
    c = float((w * off[lo:hi]).sum() / w.sum()) if w.sum() > 0 else float(off[k])
    return float(np.clip(c, -MAXMOVE, MAXMOVE))


def snap(d, pt, corner):
    x, y = pt
    xi, yi = int(round(x)), int(round(y))
    sy, sx = DIR[corner]
    H, W = d.shape
    out = [x, y]
    rows = [yi + sy * a for a in range(*ALONG)]
    cols = [xi + sx * a for a in range(*ALONG)]
    if all(0 <= r < H for r in rows) and 6 <= xi < W - 6:
        cx = _centre(d[rows][:, xi - 6:xi + 7].mean(0))
        if cx is not None:
            out[0] = xi + cx
    if all(0 <= c < W for c in cols) and 6 <= yi < H - 6:
        cy = _centre(d[yi - 6:yi + 7][:, cols].mean(1))
        if cy is not None:
            out[1] = yi + cy
    return out


def snap_all(d, frame):
    """Amended after the check (Tuệ's choice a, 7 Dec): a point that would move more than 3 px keeps v3's position."""
    out = {}
    for c in frame:
        s = snap(d, frame[c], c)
        out[c] = s if np.hypot(s[0] - frame[c][0], s[1] - frame[c][1]) <= MAXMOVE else list(frame[c])
    return out


def check():
    from PIL import Image
    import frame_finder_325 as v1
    import frame_finder2_325 as v2
    import frame_finder3_325 as v3
    ROOT = Path(__file__).resolve().parents[2] / "work/indochine-100k"
    CORNERS = v2.CORNERS
    before, after, moves = [], [], []

    def score(d, f, truth):
        s = snap_all(d, f)
        for c in CORNERS:
            before.append(float(np.hypot(*(np.array(f[c]) - truth[c]))))
            after.append(float(np.hypot(*(np.array(s[c]) - truth[c]))))
            moves.append(float(np.hypot(*(np.array(s[c]) - f[c]))))

    # dev: leave one out on the 51
    W = ROOT / "place-61-325"
    P = json.loads((W / "points.json").read_text())["sheets"]
    ids = [s for s, r in P.items() if len(r.get("frame", {})) == 4]
    D = {i: v2.dark(i) for i in ids}
    ex = {i: {c: v2.patch(D[i], *P[i]["frame"][c], 30) for c in CORNERS} for i in ids}
    n_dev = 0
    for i in ids:
        pool = {c: [ex[j][c] for j in ids if j != i and ex[j][c] is not None] for c in CORNERS}
        f = v3.find(i, D[i], pool)
        if f:
            n_dev += 1; score(D[i], f, P[i]["frame"])
    # test: the 9 answered v3-test sheets, exemplars = all 51 (as scored)
    T = ROOT / "v3-test-325"
    Q = json.loads((T / "points.json").read_text())["sheets"]
    pool = {c: [ex[j][c] for j in ids if ex[j][c] is not None] for c in CORNERS}
    half = {r["id"]: r["sheet_half"] for r in json.loads((ROOT / "first-325/live.json").read_text())["first"]}
    v1.W = T
    n_test = 0
    for r in json.loads((T / "draw.json").read_text())["sheets"]:
        sid = r["sheet"]
        im = np.asarray(Image.open(T / "pictures" / f"{sid}.jpg").convert("L"), float)
        d = np.clip(np.median(im) - im, 0, None)
        v1.HALF[sid] = half.get(sid)
        g = v1.find(T / "pictures" / f"{sid}.jpg", half.get(sid))
        if not g:
            continue
        f = {c: [float(v) for v in v2.refine(d, g[c], pool[c], 20, 30)[0]] for c in CORNERS}
        if v3.shape_ok(f):
            n_test += 1; score(d, f, Q[sid]["frame"])
    b, a, m = map(np.array, (before, after, moves))
    res = dict(sheets_dev=n_dev, sheets_test=n_test, corners=len(b),
               median_before=round(float(np.median(b)), 2), median_after=round(float(np.median(a)), 2),
               p90_before=round(float(np.percentile(b, 90)), 2), p90_after=round(float(np.percentile(a, 90)), 2),
               max_move=round(float(m.max()), 2), moved_over_0_5=int((m > 0.5).sum()),
               closer=int((a < b - 0.25).sum()), farther=int((a > b + 0.25).sum()))
    res["verdict"] = "keep snap" if res["median_after"] <= res["median_before"] + 0.5 and res["max_move"] <= MAXMOVE else "no snap"
    (ROOT / "offgrid-325/snap-check2.json").write_text(json.dumps(res, indent=1))
    print(res)


def apply():
    from PIL import Image
    O = Path(__file__).resolve().parents[2] / "work/indochine-100k/offgrid-325"
    F = json.loads((O / "found.json").read_text())
    for sid, v in F.items():
        if v["frame"]:
            im = np.asarray(Image.open(O / "pictures" / f"{sid}.jpg").convert("L"), float)
            v["frame_v3"] = v["frame"]
            v["frame"] = snap_all(np.clip(np.median(im) - im, 0, None), v["frame"])
    (O / "found-snapped.json").write_text(json.dumps(F, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    {"check": check, "apply": apply}[sys.argv[1]]()
