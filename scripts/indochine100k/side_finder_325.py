#!/usr/bin/env python3
"""1st edition (series 325): whole-side frame finder. Rule, parameters and result: docs/research/side-finder-325.md
Reuses the corner-audit helpers (live snapshot, Lab, rules cut-out). Run from the repo root with a python that has numpy, scipy, PIL, requests.
  VMA_TILES_R2=1 python scripts/indochine100k/side_finder_325.py fetch dev|heldout|rest|all|<sheet id>...
  python scripts/indochine100k/side_finder_325.py dev        # development set, against Tuệ's clicks where they exist
  python scripts/indochine100k/side_finder_325.py heldout    # once, after the freeze commit
  python scripts/indochine100k/side_finder_325.py run        # all live sheets -> run.json
  python scripts/indochine100k/side_finder_325.py report | overlay | propose
Strips come from the R2 tile host only (never the Worker). Cached under work/indochine-100k/side-strips-325/ (git-ignored)."""
import json, math, os, sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corner_audit_325 as CA
from corner_audit_325 import ROOT, CORNERS, load_live, lab_chroma, ransac_line, clicks, dev_ids, heldout_ids

D = ROOT / "work/indochine-100k/side-strips-325"
STRIPS = D / "strips"
SIDES = {"top": ("NW", "NE"), "right": ("NE", "SE"), "bottom": ("SW", "SE"), "left": ("NW", "SW")}
HORIZ = {"top", "bottom"}
INSIDE = {"top": 1, "bottom": -1, "left": 1, "right": -1}     # step towards the map along the cross axis (y for top/bottom, x for left/right)
CORNER_SIDES = {"NW": ("top", "left"), "NE": ("top", "right"), "SE": ("bottom", "right"), "SW": ("bottom", "left")}

# Fixed parameters (docs/research/side-finder-325.md). Set on the development set; not changed after the freeze commit.
P = dict(
    N_STRIPS=4, ALONG=600, ACROSS=200, KEEP_OUT=300,   # strips: 4 per side, 600 along x 200 across, centred on the live side line, none within 300 px of a corner
    CW_NEAR=40, CW_FAR=280,                            # corner-window piece: 40-280 px along the side from the corner (the audit's window)
    BRIDGE=7, ROW_INK=0.7, ROW_THIN=0.35, ROW_RISE=0.25, LINE_PAD=2,                 # rules across the side: ink runs of 41 px after closing gaps of 7 px; rules along it: rows inked over 70% of their length (or 35% and 0.25 above the median of the 13 rows round them: dashed lines), 2 px pad
    PAP_FROM=6, PAP_TO=26,                             # local paper: median colour of the non-rule pixels 6-26 px outside the candidate line
    TINT=5.0,                                          # flat colour: more than 5 Lab units from the margin paper counts as map
    HALF=80,                                           # a line is looked for within +-80 px of the live side line
    STEP=10, STRIP=10,                                 # cross-profiles: one every 10 px along, each averaged over 10 px
    PEAK_MIN=8.0, REL=0.35,
    GAP=4, BAND=8, BAND_IN=36, VALID_MIN=0.25,   # outside band 4-12 px; inside band 4-40 px
    MERGE=8, TOL=4,
    FRAME_INK=0.15,
    FRAME_MAX=22,                                      # frame lines: up to 22 px inside the line with most map just inside
    SIDE_CONTRAST=0.05, SIDE_OUTSIDE=0.15,             # a side line: over the pieces it runs through, map share 4-12 px inside minus outside at least 0.05, outside at most 0.15
    PIECE_MIN=3, SPAN_MIN=0.35,                        # a side needs 3 pieces on one line, reaching over at least 35% of the side
    PIECE_TOL=2.5, SLOPE_DEV=0.015,                    # a piece is on the line if within 2.5 px; side slope within 0.015 of the live side's
    TRIM=1.5, RMS_MAX=1.0,                             # refit: trim 1.5 px; residual limit
    PARA_MAX=0.006, ORTHO_MAX=0.006, SIZE_TOL=0.025,   # frame checks: opposite sides parallel, adjacent sides square, frame size within 2.5% of the live frame
    MOVE_MAX=90.0,                                     # a corner more than 90 px from the live corner is refused
)
INK_L, LONG, EXCL, CLOSE = CA.PRM["INK_L"], CA.PRM["LONG"], CA.PRM["EXCL"], CA.PRM["CLOSE"]


# ---------------------------------------------------------------- geometry and fetch
def side_pts(sheet, side):
    a, b = SIDES[side]
    return np.array(sheet["corners"][a]), np.array(sheet["corners"][b])


def live_line(sheet, side):
    """(a, b): the live side as v = a + b t, with t = x for top/bottom and t = y for left/right."""
    A, B = side_pts(sheet, side)
    if side in HORIZ:
        b = (B[1] - A[1]) / (B[0] - A[0]); return A[1] - b * A[0], b
    b = (B[0] - A[0]) / (B[1] - A[1]); return A[0] - b * A[1], b


def strip_boxes(sid):
    """The 4 strips of each side: {(side, k): (x0, y0, w, h)} in full-image pixels."""
    sh = load_live()[sid]
    out = {}
    for side in SIDES:
        A, B = side_pts(sh, side)
        h = side in HORIZ
        t0, t1 = (A[0], B[0]) if h else (A[1], B[1])
        lo, hi = min(t0, t1) + P["KEEP_OUT"], max(t0, t1) - P["KEEP_OUT"]
        a, b = live_line(sh, side)
        for k in range(P["N_STRIPS"]):
            tc = lo + (hi - lo) * (2 * k + 1) / (2 * P["N_STRIPS"])
            vc = a + b * tc
            w, hh = (P["ALONG"], P["ACROSS"]) if h else (P["ACROSS"], P["ALONG"])
            x0 = (tc - P["ALONG"] / 2) if h else (vc - P["ACROSS"] / 2)
            y0 = (vc - P["ACROSS"] / 2) if h else (tc - P["ALONG"] / 2)
            x0 = int(min(max(0, round(x0)), sh["w"] - w)); y0 = int(min(max(0, round(y0)), sh["h"] - hh))
            out[(side, k)] = (x0, y0, w, hh)
    return out


def fetch(ids):
    sys.path.insert(0, str(ROOT / "work/core"))
    import socket
    import urllib3.util.connection as c
    c.allowed_gai_family = lambda: socket.AF_INET
    if not os.environ.get("VMA_TILES_R2"):
        sys.exit("set VMA_TILES_R2=1 (tiles host only; never the Worker)")
    from vma_core import iiif as T
    live = load_live()
    STRIPS.mkdir(parents=True, exist_ok=True)
    got = skipped = 0
    for n, sid in enumerate(ids):
        base = "https://iiif.maparchive.vn/iiif/" + sid
        for (side, k), (x0, y0, w, h) in strip_boxes(sid).items():
            p = STRIPS / f"{sid}_{side}{k}.png"
            if p.exists():
                skipped += 1
                continue
            st = {}
            im = T.fetch_crop_level0(base, x0, y0, w, h, w, stats=st, max_workers=6)
            if st.get("coverage", 0) < 1 or im.size != (w, h):
                print("incomplete", sid, side, k, st, im.size)
                continue
            tmp = p.with_suffix(".part.png")
            im.convert("RGB").save(tmp); tmp.replace(p)
            (STRIPS / f"{sid}_{side}{k}.json").write_text(json.dumps([x0, y0]))
            got += 1
        if n % 10 == 9:
            print(n + 1, "sheets; fetched", got, "cached", skipped, flush=True)
    print("fetched", got, "cached", skipped)


# ---------------------------------------------------------------- pieces and profiles
def darkness_and_map(rgb):
    """Layout (cross, along). Returns darkness (100 - L), the ink map, the valid mask and smoothed Lab.
    Ink map = ink (Lab L below INK_L) grown by CLOSE px. Not counted (valid = 0): rows that are rules parallel to the side
    (ink over at least ROW_INK of their length, LINE_PAD px either side) and columns that are rules across the side
    (ink runs of LONG px across, closing gaps of BRIDGE px, with a 4 px fringe). Tint is judged per candidate line, against the
    paper just outside that line (see piece_candidates)."""
    from scipy import ndimage as ndi
    L, A, B = lab_chroma(rgb)
    ink = L < INK_L
    f = ink.mean(1)
    thin = (f >= P["ROW_THIN"]) & (f - ndi.median_filter(f, size=13) >= P["ROW_RISE"])         # a dashed or dotted line: thin, and well above its surroundings
    rowrule = ndi.binary_dilation((f >= P["ROW_INK"]) | thin, np.ones(2 * P["LINE_PAD"] + 1))
    iv = ndi.binary_closing(ink, np.ones((P["BRIDGE"], 1)))
    colrule = ndi.binary_dilation(ndi.binary_opening(iv, np.ones((LONG, 1))), np.ones((1, 2 * EXCL + 1)))
    excl = colrule | rowrule[:, None]
    inkmap = ndi.binary_dilation(ink & ~excl, ndi.generate_binary_structure(2, 1), iterations=CLOSE)
    lab = np.stack([ndi.uniform_filter(c, 3) for c in (L, A, B)])
    return 100 - L, inkmap, ~excl, lab


def load_pieces(sid, side):
    """Pieces of one side: each = dict(D, M, V arrays in (cross, along) layout for the side, origin (x0, y0), transposed flag).
    Pieces: the 4 strips and the two corner-window pieces (40-280 px along from each end)."""
    from PIL import Image
    sh = load_live()[sid]
    h = side in HORIZ
    pcs = []
    for k in range(P["N_STRIPS"]):
        f = STRIPS / f"{sid}_{side}{k}.png"
        if not f.exists():
            continue
        x0, y0 = json.loads(f.with_suffix(".json").read_text())
        pcs.append((f"s{k}", np.asarray(Image.open(f).convert("RGB")) / 255.0, x0, y0))
    for c_ in SIDES[side]:
        f = CA.CROPS / f"{sid}_{c_}.png"
        if not f.exists():
            continue
        wx0, wy0 = json.loads(f.with_suffix(".json").read_text())
        img = np.asarray(Image.open(f).convert("RGB")) / 255.0
        cx, cy = sh["corners"][c_]
        a, b = live_line(sh, side)
        inw = 1 if (c_ in ("NW", "SW") if h else c_ in ("NW", "NE")) else -1      # direction along the side, away from the corner
        t_c = cx if h else cy
        ta, tb = sorted((t_c + inw * P["CW_NEAR"], t_c + inw * P["CW_FAR"]))
        tm = (ta + tb) / 2; vm = a + b * tm
        if h:
            xa, xb = int(ta - wx0), int(tb - wx0); ya, yb = int(vm - 100 - wy0), int(vm + 100 - wy0)
        else:
            ya, yb = int(ta - wy0), int(tb - wy0); xa, xb = int(vm - 100 - wx0), int(vm + 100 - wx0)
        xa, ya = max(xa, 0), max(ya, 0); xb, yb = min(xb, img.shape[1]), min(yb, img.shape[0])
        if xb - xa < 100 or yb - ya < 100:
            continue
        pcs.append((f"c{c_}", img[ya:yb, xa:xb], wx0 + xa, wy0 + ya))
    out = []
    for name, rgb, x0, y0 in pcs:
        arr = rgb if h else rgb.transpose(1, 0, 2)                  # layout (cross, along)
        Dk, Mm, V, lab = darkness_and_map(arr)
        out.append(dict(name=name, D=Dk, M=Mm, V=V, lab=lab, o_along=x0 if h else y0, o_cross=y0 if h else x0))
    return out


def piece_lines(pc, a, b, s_in):
    """Every line in one piece: peaks of the median cross-profile (cross-profiles every STEP px along). For each line: its per-profile
    centres, and the map share in the band 4-12 px inside it (si) and outside it (so), judged against the paper just outside the line
    (None when too little of a band is left once rules are not counted). Returns (list of dict(pos, t, pts, si, so), why)."""
    Dk, Mm, V, lab = pc["D"], pc["M"], pc["V"], pc["lab"]
    nc, na = Dk.shape
    ts = list(range(P["STRIP"] // 2 + 1, na - P["STRIP"] // 2 - 1, P["STEP"]))
    if len(ts) < 12:
        return [], "short"
    strips = [(t - P["STRIP"] // 2, t + P["STRIP"] // 2) for t in ts]
    tmid = pc["o_along"] + na / 2
    vexp = a + b * tmid - pc["o_cross"]                 # live line position in the piece's cross axis
    lo, hi = max(int(vexp) - P["HALF"], 12), min(int(vexp) + P["HALF"], nc - 13)
    if hi - lo < 40:
        return [], "window"
    prof = np.array([Dk[lo:hi + 1, s0:s1].mean(1) for s0, s1 in strips])
    agg = np.median(prof, 0); base = np.median(agg)
    cands = [i for i in range(2, len(agg) - 2) if agg[i] == agg[i - 2:i + 3].max() and agg[i] - base >= P["PEAK_MIN"]]
    if not cands:
        return [], "no line"
    top = max(agg[i] - base for i in cands)
    cands = [i for i in cands if agg[i] - base >= P["REL"] * top]       # rules are strong; map detail is faint

    def share(rows, pap, ink_only=False):
        rows = [r for r in rows if 0 <= r < nc]
        if not rows:
            return None
        v = sum(V[r, s0:s1].sum() for r in rows for s0, s1 in strips)
        tot = len(rows) * sum(s1 - s0 for s0, s1 in strips)
        if v < P["VALID_MIN"] * tot:
            return None
        hit = 0.0
        for r in rows:
            de = np.sqrt(((lab[:, r, :] - pap[:, None]) ** 2).sum(0)) > P["TINT"]
            for s0, s1 in strips:
                m = (Mm[r, s0:s1] > 0) if ink_only else ((Mm[r, s0:s1] > 0) | de[s0:s1])
                hit += float(m[V[r, s0:s1] > 0].sum())
        return hit / v

    def local_paper(y):
        rows = [r for r in range(y - s_in * P["PAP_FROM"], y - s_in * P["PAP_TO"], -s_in) if 0 <= r < nc]
        cols = np.concatenate([lab[:, r, :][:, V[r] > 0] for r in rows], axis=1) if rows else np.zeros((3, 0))
        return np.median(cols, 1) if cols.shape[1] >= 200 else None
    out = []
    for g in cands:
        pts = []
        for k, pr in enumerate(prof):
            win = slice(max(0, g - P["TOL"]), g + P["TOL"] + 1)
            j = win.start + int(np.argmax(pr[win]))
            bk = np.median(pr)
            if pr[j] - bk < P["PEAK_MIN"] / 2:
                continue
            ww = np.arange(j - 3, j + 4); ww = ww[(ww >= 0) & (ww < len(pr))]
            vv = np.clip(pr[ww] - bk, 0, None)
            if vv.sum() <= 0:
                continue
            pts.append((pc["o_along"] + ts[k], pc["o_cross"] + lo + float((ww * vv).sum() / vv.sum())))
        if len(pts) < max(8, len(ts) // 3):
            continue
        y = lo + g
        pap = local_paper(y)
        si = so = soi = None
        if pap is not None:
            si = share(range(y + s_in * P["GAP"], y + s_in * (P["GAP"] + P["BAND_IN"]), s_in), pap)
            so = share(range(y - s_in * P["GAP"], y - s_in * (P["GAP"] + P["BAND"]), -s_in), pap)
            soi = share(range(y - s_in * P["GAP"], y - s_in * (P["GAP"] + P["BAND"]), -s_in), pap, True)
        v = np.array([q[1] for q in pts])
        out.append(dict(pos=float(np.median(v)), t=float(np.median([q[0] for q in pts])), pts=pts, si=si, so=so, soi=soi))
    return out, ("" if out else "too few profiles")


def families(per):
    """Group the lines of all pieces into straight lines running along the whole side. Repeatedly: the line through pairs of pieces'
    lines (slope within SLOPE_DEV of the live side's) that most pieces sit on (within PIECE_TOL px); take it, remove its lines, go on."""
    have = [(i, g) for i, p in enumerate(per) for g in p["lines"]]
    fams = []
    while True:
        best = None
        for x in range(len(have)):
            for y in range(x + 1, len(have)):
                (i, g), (j, h) = have[x], have[y]
                if i == j or abs(h["t"] - g["t"]) < 200:
                    continue
                bb = (h["pos"] - g["pos"]) / (h["t"] - g["t"])
                if abs(bb - per[0]["b0"]) > P["SLOPE_DEV"]:
                    continue
                aa = g["pos"] - bb * g["t"]
                sup = {}
                for k, (m, q) in enumerate(have):
                    r = abs(q["pos"] - (aa + bb * q["t"]))
                    if r <= P["PIECE_TOL"] and (m not in sup or r < sup[m][0]):
                        sup[m] = (r, k)
                if best is None or len(sup) > best[0]:
                    best = (len(sup), aa, bb, sorted(v[1] for v in sup.values()))
        if best is None or best[0] < P["PIECE_MIN"]:
            return fams
        fams.append(dict(n=best[0], a=best[1], b=best[2], members=[have[k] for k in best[3]]))
        gone = set(best[3])
        have = [h for k, h in enumerate(have) if k not in gone]


def fit_side(sid, side):
    """One side's map-edge line from all its pieces. Returns dict(ok, why, a, b, rms, n_pieces, span, fams[...])."""
    sh = load_live()[sid]
    a0, b0 = live_line(sh, side)
    s_in = INSIDE[side]
    per = []
    for pc in load_pieces(sid, side):
        g, why = piece_lines(pc, a0, b0, s_in)
        per.append(dict(name=pc["name"], lines=g, why=why, t=pc["o_along"], b0=b0))
    A, B = side_pts(sh, side)
    L = abs((B[0] - A[0]) if side in HORIZ else (B[1] - A[1]))
    fams = families(per)
    info = dict(fams=[], pieces=[dict(name=p["name"], why=p["why"], pos=[round(g["pos"], 1) for g in p["lines"]]) for p in per])
    for f in fams:
        ci = [g["si"] - g["so"] for _, g in f["members"] if g["si"] is not None and g["so"] is not None]
        so = [g["so"] for _, g in f["members"] if g["so"] is not None]
        f["contrast"] = float(np.mean(ci)) if len(ci) >= 2 else None
        f["outside"] = float(np.mean(so)) if len(so) >= 2 else None
        soi = [g["soi"] for _, g in f["members"] if g["soi"] is not None]
        f["outside_ink"] = float(np.mean(soi)) if len(soi) >= 2 else None
        info["fams"].append(dict(n=f["n"], at=round(f["a"] + f["b"] * np.mean([g["t"] for _, g in f["members"]]), 1), contrast=f["contrast"], outside=f["outside"], outside_ink=f["outside_ink"], n_judged=len(ci)))
    elig = [f for f in fams if f["contrast"] is not None and f["contrast"] >= P["SIDE_CONTRAST"] and f["outside"] <= P["SIDE_OUTSIDE"]]
    if not fams:
        return dict(ok=False, why="no line seen in 3 pieces", **info)
    if not elig:
        return dict(ok=False, why="no line has map inside and none outside", **info)
    # frame group: from the line with most map inside (and none outside), every continuous line up to FRAME_MAX px further in that has no
    # ink just outside it (or whose outside is all rules) (flat colour between frame lines is allowed). The map's own edge is the innermost of them.
    tm = float(np.mean([g["t"] for f in elig for _, g in f["members"]]))
    at = lambda f: f["a"] + f["b"] * tm
    first = max(elig, key=lambda f: f["contrast"])           # most map just inside
    group = [f for f in fams if 0 <= (at(f) - at(first)) * s_in <= P["FRAME_MAX"] and (f is first or f["outside_ink"] is None or f["outside_ink"] <= P["FRAME_INK"])]
    top = max(group, key=lambda f: at(f) * s_in)               # innermost
    info["chosen"] = dict(first=round(at(first), 1), edge=round(at(top), 1), group=len(group))
    pts = [p for _, g in top["members"] for p in g["pts"]]
    t = np.array([q[0] for q in pts]); v = np.array([q[1] for q in pts])
    aa, bb = top["a"], top["b"]
    for _ in range(3):
        m = np.abs(v - (aa + bb * t)) <= P["TRIM"]
        if m.sum() < 12:
            return dict(ok=False, why="fit lost its points", **info)
        bb, aa = np.polyfit(t[m], v[m], 1)
    m = np.abs(v - (aa + bb * t)) <= P["TRIM"]
    rms = float(np.sqrt(np.mean((v[m] - (aa + bb * t[m])) ** 2)))
    span = (max(g["t"] for _, g in top["members"]) - min(g["t"] for _, g in top["members"])) / L
    info.update(a=float(aa), b=float(bb), rms=rms, n_pieces=top["n"], span=float(span), n_pts=int(m.sum()))
    if span < P["SPAN_MIN"]:
        return dict(ok=False, why="pieces cover too little of the side", **info)
    if rms > P["RMS_MAX"]:
        return dict(ok=False, why="fit residual too large", **info)
    return dict(ok=True, why="", **info)


def intersect(top_or_bottom, left_or_right):
    h, v = top_or_bottom, left_or_right        # y = ah + bh x ; x = av + bv y
    x = (v["a"] + v["b"] * h["a"]) / (1 - v["b"] * h["b"]); y = h["a"] + h["b"] * x
    return float(x), float(y)


def find_sheet(sid):
    """Four sides, frame checks, corners. Returns dict(sides{...}, corners{c: dict(ok, why, x, y)}, checks[...])."""
    sh = load_live()[sid]
    sides = {}
    for s in SIDES:
        try:
            sides[s] = fit_side(sid, s)
        except Exception as e:
            sides[s] = dict(ok=False, why=f"error: {type(e).__name__}: {e}")
    bad = {}                                                     # side -> reason it is refused by a frame check
    ok = {s for s, r in sides.items() if r["ok"]}
    checks = []
    for p, q in (("top", "bottom"), ("left", "right")):
        if p in ok and q in ok:
            d = abs(sides[p]["b"] - sides[q]["b"])
            if d > P["PARA_MAX"]:
                bad[p] = bad[q] = f"opposite sides not parallel ({d:.4f})"
            checks.append((p, q, "parallel", d))
    for p in ("top", "bottom"):
        for q in ("left", "right"):
            if p in ok and q in ok:
                d = abs(sides[p]["b"] + sides[q]["b"])
                if d > P["ORTHO_MAX"]:
                    bad.setdefault(p, f"adjacent sides not square ({p}/{q} {d:.4f})"); bad.setdefault(q, f"adjacent sides not square ({p}/{q} {d:.4f})")
                checks.append((p, q, "square", d))
    cs = {}
    for c_ in CORNERS:
        sa, sb = CORNER_SIDES[c_]
        hs, vs = (sa, sb)
        why = [f"{s}: {sides[s]['why']}" for s in (sa, sb) if not sides[s]["ok"]] + [f"{s}: {bad[s]}" for s in (sa, sb) if s in bad]
        if why:
            cs[c_] = dict(ok=False, why="; ".join(why)); continue
        x, y = intersect(sides[hs], sides[vs])
        lx, ly = sh["corners"][c_]
        d = math.hypot(x - lx, y - ly)
        cs[c_] = dict(ok=True, why="", x=x, y=y, move=d)
        if d > P["MOVE_MAX"]:
            cs[c_] = dict(ok=False, why=f"corner {d:.0f} px from the live corner", x=x, y=y)
    # frame size against the live frame (only when all four corners answered)
    if all(cs[c]["ok"] for c in CORNERS):
        nw, ne, se, sw = (np.array([cs[c]["x"], cs[c]["y"]]) for c in CORNERS)
        L = [np.array(sh["corners"][c]) for c in CORNERS]
        for nm, new, old in (("width", (np.linalg.norm(ne - nw) + np.linalg.norm(se - sw)) / 2, (np.linalg.norm(L[1] - L[0]) + np.linalg.norm(L[2] - L[3])) / 2),
                             ("height", (np.linalg.norm(sw - nw) + np.linalg.norm(se - ne)) / 2, (np.linalg.norm(L[3] - L[0]) + np.linalg.norm(L[2] - L[1])) / 2)):
            if abs(new / old - 1) > P["SIZE_TOL"]:
                for c in CORNERS:
                    cs[c] = dict(ok=False, why=f"frame {nm} differs from the live frame by {100 * (new / old - 1):+.1f}%")
                break
    return dict(sides=sides, corners=cs, checks=checks)


# ---------------------------------------------------------------- development, held-out, run
def have_all(sid):
    return all((STRIPS / f"{sid}_{s}{k}.png").exists() for s in SIDES for k in range(P["N_STRIPS"])) and \
        all((CA.CROPS / f"{sid}_{c}.png").exists() for c in CORNERS)


def worst12_ids():
    r = json.loads((CA.D / "audit.json").read_text())
    w = {}
    for x in r:
        if x["ok"] and (x["sid"] not in w or x["d_px"] > w[x["sid"]]["d_px"]):
            w[x["sid"]] = x
    return [x["sid"] for x in sorted(w.values(), key=lambda x: -x["d_px"])[:12]]


def dev_set():
    s = dev_ids()
    return s + [i for i in worst12_ids() if i not in s]


def score(ids, label):
    live, ck = load_live(), clicks()
    rows = []
    from multiprocessing import Pool
    with Pool(3) as pool:
        results = pool.map(find_sheet, ids, chunksize=1)
    for sid, res in zip(ids, results):
        for c_ in CORNERS:
            r = res["corners"][c_]
            row = dict(sid=sid, name=live[sid]["name"], c=c_, ok=r["ok"], why=r["why"])
            lx, ly = live[sid]["corners"][c_]
            if r["ok"]:
                row.update(x=r["x"], y=r["y"], dlive=math.hypot(r["x"] - lx, r["y"] - ly))
                if sid in ck:
                    row["dclick"] = math.hypot(r["x"] - ck[sid][c_][0], r["y"] - ck[sid][c_][1])
            rows.append(row)
    return rows


def summarize(rows, label):
    n = len(rows); a = [r for r in rows if r["ok"]]
    dc = [r["dclick"] for r in a if "dclick" in r]
    out = dict(set=label, sheets=len({r["sid"] for r in rows}), corners=n, answered=len(a), coverage=len(a) / n)
    if dc:
        out.update(with_click=len(dc), median_click_px=float(np.median(dc)), p90_click_px=CA.pct(dc, .9), max_click_px=max(dc),
                   over6=sum(1 for v in dc if v > 6))
    return out


# ---------------------------------------------------------------- held-out, run, report, overlay, proposal, page rows
RUN = D / "run.json"


def heldout_set():
    dv = set(dev_set())
    return [i for i in heldout_ids() if i not in dv]


def heldout():
    """The held-out check, run once after the freeze commit: finder against Tuệ's clicks on the sheets kept back."""
    ids = heldout_set()
    assert all(have_all(i) for i in ids), "fetch heldout first"
    rows = score(ids, "heldout")
    res = summarize(rows, "heldout")
    res["bars"] = dict(median_le_2=bool(res["median_click_px"] <= 2), none_over_6=bool(res["over6"] == 0), coverage_ge_80pct=bool(res["coverage"] >= 0.8))
    worst = sorted((r for r in rows if "dclick" in r), key=lambda r: -r["dclick"])[:6]
    res["worst"] = [dict(name=r["name"], c=r["c"], px=round(r["dclick"], 1)) for r in worst]
    (D / "heldout.json").write_text(json.dumps(dict(summary=res, rows=rows), indent=1))
    print(json.dumps(res, indent=1))


def run():
    """Every live sheet -> run.json (one row per corner)."""
    from multiprocessing import Pool
    live = load_live()
    ids = sorted(live)
    miss = [i for i in ids if not have_all(i)]
    if miss:
        sys.exit(f"{len(miss)} sheets lack strips: fetch first")
    old = {(r["sid"], r["c"]): r for r in json.loads((CA.D / "audit.json").read_text())}
    with Pool(3) as pool:
        results = pool.map(find_sheet, ids, chunksize=2)
    rows = []
    for sid, res in zip(ids, results):
        (mx, my), gr = CA.scales_and_ground(sid)
        for c_ in CORNERS:
            r = res["corners"][c_]; lx, ly = live[sid]["corners"][c_]; o = old[(sid, c_)]
            row = dict(sid=sid, name=live[sid]["name"], c=c_, live=[lx, ly], ok=r["ok"], why=r["why"], mx=mx, my=my, ground=gr[c_],
                       old_ok=o["ok"], old_new=o.get("new"))
            if r["ok"]:
                dx, dy = r["x"] - lx, r["y"] - ly
                row.update(new=[r["x"], r["y"]], dx=dx, dy=dy, d_px=float(np.hypot(dx, dy)), d_m=float(np.hypot(dx * mx, dy * my)))
                if o["ok"]:
                    row["d_old_px"] = float(np.hypot(r["x"] - o["new"][0], r["y"] - o["new"][1]))
            rows.append(row)
    RUN.write_text(json.dumps(rows))
    print(len(rows), "corners ->", RUN)


def report():
    import math, collections
    rows = json.loads(RUN.read_text()); live = load_live()
    out = []; W = out.append
    n = len(rows); ans = [r for r in rows if r["ok"]]; ref = [r for r in rows if not r["ok"]]
    W(f"sheets {len({r['sid'] for r in rows})}; corners {n}; answered {len(ans)} ({100 * len(ans) / n:.0f}%); refused {len(ref)}")
    why = collections.Counter()
    for r in ref:
        for part in r["why"].split(";"):
            q = part.strip(); why[q.split(": ", 1)[-1]] += 1
    W("refusal reasons: " + "; ".join(f"{k}: {v}" for k, v in why.most_common()))
    sh_all = collections.Counter(r["sid"] for r in ans)
    W(f"sheets with all 4 corners answered {sum(1 for v in sh_all.values() if v == 4)}; with none {len(live) - len(sh_all)}")
    dp = [r["d_px"] for r in ans]; dm = [r["d_m"] for r in ans]
    W(f"|new - live| px: median {np.median(dp):.1f}, p90 {CA.pct(dp, .9):.1f}, p99 {CA.pct(dp, .99):.1f}, max {max(dp):.1f}")
    W(f"|new - live| m:  median {np.median(dm):.1f}, p90 {CA.pct(dm, .9):.1f}, max {max(dm):.1f}")
    W(f"moved over 3 / 6 / 10 / 20 px: {sum(v > 3 for v in dp)} / {sum(v > 6 for v in dp)} / {sum(v > 10 for v in dp)} / {sum(v > 20 for v in dp)}; over 100 m: {sum(v > 100 for v in dm)}")
    W(f"sheets with a corner moved over 6 px: {len({r['sid'] for r in ans if r['d_px'] > 6})}")
    both = [r for r in ans if "d_old_px" in r]
    do = [r["d_old_px"] for r in both]
    W(f"corner-window finder (audit) answered {sum(r['old_ok'] for r in rows)}; both finders answer {len(both)}: |new - old| median {np.median(do):.1f}, p90 {CA.pct(do, .9):.1f}, max {max(do):.1f}; over 3 px: {sum(v > 3 for v in do)}; over 6 px: {sum(v > 6 for v in do)}")
    W(f"new answers where the audit refused: {sum(1 for r in ans if not r['old_ok'])}; audit answered, new refuses: {sum(1 for r in ref if r['old_ok'])}")
    W("")
    W("worst corner per sheet, top 20 (px / m):")
    worst = {}
    for r in ans:
        if r["sid"] not in worst or r["d_px"] > worst[r["sid"]]["d_px"]:
            worst[r["sid"]] = r
    for r in sorted(worst.values(), key=lambda r: -r["d_px"])[:20]:
        W(f"  {r['name']:26} {r['c']}  {r['d_px']:6.1f} px  {r['d_m']:6.0f} m   (dx {r['dx']:+.1f}, dy {r['dy']:+.1f})")
    # seams
    byg = [r for r in rows if r["ground"]]
    pairs = []
    for i, a in enumerate(byg):
        for b in byg[i + 1:]:
            if a["sid"] == b["sid"]:
                continue
            ga, gb = a["ground"], b["ground"]
            d = math.hypot((ga[0] - gb[0]) * 111320 * math.cos(math.radians(ga[1])), (ga[1] - gb[1]) * 110574)
            if d <= 50:
                pairs.append((a, b))
    gap = []
    for a, b in pairs:
        if a["ok"] and b["ok"]:
            e = ((a["dx"] * a["mx"]) - (b["dx"] * b["mx"]), -(a["dy"] * a["my"]) + (b["dy"] * b["my"]))
            gap.append(math.hypot(*e))
    one = sum(1 for a, b in pairs if a["ok"] != b["ok"])
    W("")
    W(f"shared corner points: {len(pairs)} pairs; both corners answered by the new finder: {len(gap)}; only one answered: {one}")
    if gap:
        W(f"gap at those corners before moving (estimate: difference of the two corners' errors), m: median {np.median(gap):.0f}, p90 {CA.pct(gap, .9):.0f}, max {max(gap):.0f}; over 50 m: {sum(v > 50 for v in gap)}; over 100 m: {sum(v > 100 for v in gap)}; over 200 m: {sum(v > 200 for v in gap)}")
        W("gap after moving both corners to the new points: 0 at the corner (both sit on the one grid corner); not an independent measure")
    # corners the audit's finder answered on both for comparison of its seam estimate
    gap_old = []
    for a, b in pairs:
        if a["old_ok"] and b["old_ok"]:
            ea = ((a["old_new"][0] - a["live"][0]) * a["mx"], -(a["old_new"][1] - a["live"][1]) * a["my"])
            eb = ((b["old_new"][0] - b["live"][0]) * b["mx"], -(b["old_new"][1] - b["live"][1]) * b["my"])
            gap_old.append(math.hypot(ea[0] - eb[0], ea[1] - eb[1]))
    W(f"for comparison, the audit's finder: {len(gap_old)} pairs, median {np.median(gap_old):.0f} m, p90 {CA.pct(gap_old, .9):.0f} m")
    txt = "\n".join(out)
    (D / "report.txt").write_text(txt + "\n"); print(txt)


def overlay():
    import random
    from PIL import Image, ImageDraw
    rows = [r for r in json.loads(RUN.read_text()) if r["ok"] and r["d_px"] > 6]
    rows = random.Random(20261209).sample(rows, 12)
    half, scale = 100, 3
    tiles = []
    for r in rows:
        sid, c_ = r["sid"], r["c"]
        im = Image.open(CA.CROPS / f"{sid}_{c_}.png").convert("RGB"); x0, y0 = json.loads((CA.CROPS / f"{sid}_{c_}.json").read_text())
        mx_, my_ = (r["live"][0] + r["new"][0]) / 2, (r["live"][1] + r["new"][1]) / 2
        ox, oy = int(min(max(0, mx_ - x0 - half), 600 - 2 * half)), int(min(max(0, my_ - y0 - half), 600 - 2 * half))
        t = im.crop((ox, oy, ox + 2 * half, oy + 2 * half)).resize((2 * half * scale, 2 * half * scale), Image.LANCZOS)
        d = ImageDraw.Draw(t)
        for (x, y), col in ((r["live"], (230, 0, 0)), (r["new"], (0, 190, 0))):
            X, Y = (x - x0 - ox) * scale, (y - y0 - oy) * scale
            d.line([X - 14, Y, X + 14, Y], fill=col, width=2); d.line([X, Y - 14, X, Y + 14], fill=col, width=2)
        d.rectangle([0, 0, 2 * half * scale, 16], fill=(255, 255, 255))
        d.text((4, 2), f"{r['name']} {c_}: {r['d_px']:.0f} px, {r['d_m']:.0f} m", fill=(0, 0, 0))
        tiles.append(t)
    cols = 4; rws = 3
    Wd = Image.new("RGB", (cols * 2 * half * scale, rws * 2 * half * scale), "white")
    for i, t in enumerate(tiles):
        Wd.paste(t, ((i % cols) * 2 * half * scale, (i // cols) * 2 * half * scale))
    path = D / "moved12.png"; Wd.save(path); print(path, Wd.size)


def propose():
    """proposed-corrections.json (every answered corner) and side-finder.json (the rows the yes/no page draws from)."""
    rows = json.loads(RUN.read_text())
    prop = [dict(sheet=r["sid"], name=r["name"], corner=r["c"], live_px=[round(v, 1) for v in r["live"]], new_px=[round(v, 1) for v in r["new"]],
                 distance_px=round(r["d_px"], 1), distance_m=round(r["d_m"], 1), old_finder_px=([round(v, 1) for v in r["old_new"]] if r["old_ok"] else None),
                 on_page=bool(r["d_px"] > 6 or ("d_old_px" in r and r["d_old_px"] > 3)))
            for r in rows if r["ok"]]
    (D / "proposed-corrections.json").write_text(json.dumps(dict(
        note="PROPOSAL ONLY. Needs Tuệ's page answers and his yes; read the live annotations afresh before any write. Nothing was written to Allmaps, Supabase or the site.",
        snapshot="work/indochine-100k/first-325/live-after-write-2026-12-07.json", corrections=prop), indent=1))
    sel = [r for r in rows if r["ok"] and (r["d_px"] > 6 or ("d_old_px" in r and r["d_old_px"] > 3))]
    (CA.D / "side-finder.json").write_text(json.dumps(sel))
    print(len(prop), "proposed;", len(sel), "page rows ->", CA.D / "side-finder.json")


SEAM_LOOK_M = 100.0     # audit pairs with an estimated gap above this (m) put both their corners on the look page


def seam_pairs(rows):
    """Pairs of corners of two sheets on one ground point (control points within 50 m), as in report()."""
    byg = [r for r in rows if r["ground"]]
    out = []
    for i, a in enumerate(byg):
        for b in byg[i + 1:]:
            if a["sid"] == b["sid"]:
                continue
            ga, gb = a["ground"], b["ground"]
            if math.hypot((ga[0] - gb[0]) * 111320 * math.cos(math.radians(ga[1])), (ga[1] - gb[1]) * 110574) <= 50:
                out.append((a, b))
    return out


def look():
    """The one look page for Tuệ -> corner-audit-325/union.json (rows for corner_yn_325.py with CORNER_AUDIT_NAME=union CORNER_YN_MIN=-1).
    Union of (a) corners where either finder moves the live corner by more than 6 px, (b) corners where the two finders differ by more than
    3 px, (c) corners of the audit's worst seams (estimated gap over SEAM_LOOK_M). Shown: the side finder's corner where it answered, else the
    corner-window finder's, else the live corner. prio = seam size in m (the larger of the corner's worst pair gap, audit or side finder, and its
    own largest move), so the list starts with the corners that matter most."""
    rows = json.loads(RUN.read_text())
    gap = {}                                                       # (sid, c) -> worst pair gap in m
    ngap_audit = 0
    for a, b in seam_pairs(rows):
        for tag, ga in (("old", a["old_ok"] and b["old_ok"]), ("new", a["ok"] and b["ok"])):
            if not ga:
                continue
            pa = (a["old_new"] if tag == "old" else a["new"]); pb = (b["old_new"] if tag == "old" else b["new"])
            e = ((pa[0] - a["live"][0]) * a["mx"] - (pb[0] - b["live"][0]) * b["mx"], -(pa[1] - a["live"][1]) * a["my"] + (pb[1] - b["live"][1]) * b["my"])
            g = math.hypot(*e)
            if tag == "old" and g > SEAM_LOOK_M:
                ngap_audit += 1
                for r in (a, b):
                    gap.setdefault((r["sid"], r["c"]), {})["c"] = True
            for r in (a, b):
                k = gap.setdefault((r["sid"], r["c"]), {}); k["g"] = max(k.get("g", 0.0), g)
    out, why = [], {"a": 0, "b": 0, "c": 0}
    for r in rows:
        k = gap.get((r["sid"], r["c"]), {})
        mv_side = r["d_px"] if r["ok"] else 0.0
        mv_old = math.hypot(r["old_new"][0] - r["live"][0], r["old_new"][1] - r["live"][1]) if r["old_ok"] else 0.0
        a_ = mv_side > 6 or mv_old > 6
        b_ = "d_old_px" in r and r["d_old_px"] > 3
        c_ = bool(k.get("c"))
        if not (a_ or b_ or c_):
            continue
        for key, v in (("a", a_), ("b", b_), ("c", c_)):
            why[key] += v
        if r["ok"]:
            pos, kind = r["new"], "side"
        elif r["old_ok"]:
            pos, kind = r["old_new"], "window"
        else:
            pos, kind = r["live"], "live"
        m = max(mv_side * r["mx"] if r["ok"] else 0.0, mv_old * r["mx"], k.get("g", 0.0))
        d = math.hypot(pos[0] - r["live"][0], pos[1] - r["live"][1])
        out.append(dict(sid=r["sid"], name=r["name"], c=r["c"], live=r["live"], ok=kind != "live", new=pos, d_px=d, kind=kind, prio=round(m, 1),
                        in_a=a_, in_b=b_, in_c=c_))
    out.sort(key=lambda r: -r["prio"])
    (CA.D / "union.json").write_text(json.dumps(out))
    kinds = {k: sum(r["kind"] == k for r in out) for k in ("side", "window", "live")}
    print(f"union: {len(out)} corners (a {why['a']}, b {why['b']}, c {why['c']}); shown on {kinds}; "
          f"audit seam pairs over {SEAM_LOOK_M:.0f} m (both audit answers): {ngap_audit}; sheets {len({r['sid'] for r in out})}")
    print("prio m: ", [r["prio"] for r in out[:5]], "...", [r["prio"] for r in out[-3:]])


if __name__ == "__main__":
    cmd = sys.argv[1]
    live = load_live()
    if cmd == "fetch":
        a = sys.argv[2:] or ["dev"]
        dv = dev_set(); ho = heldout_ids()
        ids = dv if a == ["dev"] else ho if a == ["heldout"] else sorted(live) if a == ["all"] else \
            [i for i in sorted(live) if i not in dv and i not in ho] if a == ["rest"] else a
        fetch(ids)
    elif cmd in ("heldout", "run", "report", "overlay", "propose", "look"):
        globals()[cmd]()
    elif cmd == "dev":
        ids = [i for i in dev_set() if have_all(i)]
        rows = score(ids, "dev")
        for r in rows:
            print(f"{r['name'][:22]:22} {r['c']} {'ok ' if r['ok'] else 'REF'} live {r.get('dlive', float('nan')):6.1f} click {r.get('dclick', float('nan')):6.1f}  {r['why'][:110]}")
        print(json.dumps(summarize(rows, "dev"), indent=1))
