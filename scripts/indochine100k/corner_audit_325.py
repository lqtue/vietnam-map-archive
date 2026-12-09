#!/usr/bin/env python3
"""1st edition (series 325): audit the four frame corners of every live sheet.
Rule, parameters and result: docs/research/corner-audit-325.md

Run from the repo root, with the OCR venv python (numpy, scipy, PIL, requests):
  VMA_TILES_R2=1 python scripts/indochine100k/corner_audit_325.py fetch [dev|all|<sheet id>...]
  python scripts/indochine100k/corner_audit_325.py dev        # development set only
  python scripts/indochine100k/corner_audit_325.py audit      # every live corner -> audit.json
  python scripts/indochine100k/corner_audit_325.py report     # numbers, seams, blind tests
  python scripts/indochine100k/corner_audit_325.py overlay    # 12 worst corners picture
Crops come from the R2 tile host only (never the Worker). Cached under work/indochine-100k/corner-audit-325/crops/."""
import json, os, re, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve()
ROOT = HERE.parents[2]
D = ROOT / "work/indochine-100k/corner-audit-325"
CROPS = D / "crops"
LIVE = ROOT / "work/indochine-100k/first-325/live-after-write-2026-12-07.json"
S = 600                                   # window size, full-resolution pixels
CORNERS = ("NW", "NE", "SE", "SW")        # polygon order in the live mask
INWARD = {"NW": (1, 1), "NE": (-1, 1), "SE": (-1, -1), "SW": (1, -1)}   # (x, y) direction towards the map
M_PER_PX = 8.5

# development set (names fixed in the rule): the examples Tuệ named, with their neighbours
DEV_IDS = {
    "f6dad58d-cd7e-4ed5-9a2a-896cfd299d4e": "Hai -Phong (W)",
    "7e18a262-cd46-4be7-841e-2667c097970a": "Hai -Phong (E)",
    "d51c7031-b35a-4f11-8085-66bbcb4aed54": "Pho Binh Gia (W)",
    "c8d3e7fa-77a8-4f2c-ac41-0ceea7ba6cb3": "That- Khe (W)",
    "fb316eef-cc4c-4962-be72-998e45f7daa0": "Hanoi (E)",
    "427427a1-7b44-49c7-96fe-34048cbdd20f": "An -Chau (W)",
    "20ca3c18-d5a2-4f81-a94a-740599acd864": "Bac - Ninh (E)",
}

# development set 2: the 17 sheets whose corners Tuệ clicked first (place-61-325/corner-dev.json). The other 34 clicked
# sheets (corner-test.json, corner-test2.json) are held out: read only after the finder is frozen.
CLICKS = ROOT / "work/indochine-100k/place-61-325"


def dev_ids():
    return list(DEV_IDS) + [i for i in json.loads((CLICKS / "corner-dev.json").read_text()) if i not in DEV_IDS]


def heldout_ids():
    return [i for f in ("corner-test.json", "corner-test2.json") for i in json.loads((CLICKS / f).read_text())]


def clicks():
    """Tuệ's hand corners, {sheet id: {NW: (x, y), ...}} in full-resolution pixels (clicked on half-size pictures)."""
    P = json.loads((CLICKS / "points.json").read_text())["sheets"]
    nm = {"top left": "NW", "top right": "NE", "bottom right": "SE", "bottom left": "SW"}
    return {k: {nm[f]: (2 * x, 2 * y) for f, (x, y) in v["frame"].items()} for k, v in P.items() if v.get("frame")}


_LIVE = {}


def load_live():
    """{sheet id: {name, w, h, corners {NW: (x, y), ...}}} for every live 1st-edition sheet."""
    if _LIVE:
        return _LIVE
    L = json.loads(LIVE.read_text())
    names = {s["id"]: s for s in L["first"]}
    out = {}
    for i, a in L["ann"].items():
        it = a["items"][0]
        pts = [(float(x), float(y)) for x, y in re.findall(r"(-?[\d.]+),(-?[\d.]+)", it["target"]["selector"]["value"])]
        src = it["target"]["source"]
        out[i] = {"name": names[i]["name"], "w": src["width"], "h": src["height"],
                  "corners": dict(zip(CORNERS, pts))}
    _LIVE.update(out)
    return out


def origin(sheet, c):
    x, y = sheet["corners"][c]
    x0 = min(max(0, round(x) - S // 2), sheet["w"] - S)
    y0 = min(max(0, round(y) - S // 2), sheet["h"] - S)
    return x0, y0


def fetch(ids):
    sys.path.insert(0, str(ROOT / "work/core"))
    import socket
    import urllib3.util.connection as c
    c.allowed_gai_family = lambda: socket.AF_INET
    if not os.environ.get("VMA_TILES_R2"):
        sys.exit("set VMA_TILES_R2=1 (tiles host only; never the Worker)")
    from vma_core import iiif as T
    live = load_live()
    CROPS.mkdir(parents=True, exist_ok=True)
    got = skipped = 0
    for sid in ids:
        base = "https://iiif.maparchive.vn/iiif/" + sid
        for c_ in CORNERS:
            p = CROPS / f"{sid}_{c_}.png"
            if p.exists():
                skipped += 1
                continue
            x0, y0 = origin(live[sid], c_)
            st = {}
            im = T.fetch_crop_level0(base, x0, y0, S, S, S, stats=st, max_workers=6)
            if st.get("coverage", 0) < 1 or im.size != (S, S):
                print("incomplete", sid, c_, st, im.size)
                continue
            im.convert("RGB").save(p)
            (CROPS / f"{sid}_{c_}.json").write_text(json.dumps([x0, y0]))
            got += 1
    print("fetched", got, "cached", skipped)


# ---------------------------------------------------------------- the finder
# Fixed parameters (docs/research/corner-audit-325.md, "Finder"). Do not tune on any sheet outside the development set.
PRM = dict(
    NEAR=40, FAR=280, STEP=10, STRIP=10,     # cross-profiles: one every STEP px, 40-280 px inward of the live corner, STRIP px wide
    SEARCH=60,                               # a line is looked for within +-SEARCH px of the live corner
    PEAK_MIN=8.0, REL=0.35,                  # a candidate: local peak of the median profile, 8 darkness units over its median, and 35% of the strongest peak
    INK_L=65, LONG=41, EXCL=4,               # ink = Lab L below 65; a straight run of ink 41 px long is a rule; rules and 4 px around them are not counted
    CLOSE=2,                                 # map ink is grown by 2 px (fills the gaps between contour lines)
    GAP=4, BAND=8, VALID_MIN=0.4,            # map share is taken in bands 4-12 px either side of a line, over pixels that are not rules (at least 40% of the band)
    CONTRAST_MIN=0.20, OUTSIDE_MAX=0.10,     # map line: inside share minus outside share at least 0.20, and outside share at most 0.10
    MERGE=8,                                 # eligible lines within 8 px are one thick or double line (the one with most contrast is kept)
    TOL=4,                                   # per profile: the line's peak is taken within +-4 px of the preliminary line
    INL=1.5, MIN_INL=15,                     # robust fit: inlier distance (px); at least 15 of the 25 profiles must agree
    RMS_MAX=1.0, SLOPE_MAX=0.02,             # fit residual (px) and tilt limits
    EXT_MIN=0.6, EXT_FROM=10, EXT_TO=80,     # a line that stays dark over 60% of the 10-80 px beyond the crossing runs on into the margin
)


def lab_chroma(rgb):
    """sRGB (0-1) to CIE Lab, D65."""
    c = np.where(rgb > 0.04045, ((rgb + 0.055) / 1.055) ** 2.4, rgb / 12.92)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ M.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return 116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])


def ransac_line(t, v, inl):
    """Line v = a + b t through most points (within inl px); least squares on the inliers. Returns (a, b, mask) or None."""
    t, v = np.asarray(t, float), np.asarray(v, float)
    best = None
    for i in range(len(t)):
        for j in range(i + 1, len(t)):
            if t[j] == t[i]:
                continue
            b = (v[j] - v[i]) / (t[j] - t[i]); a = v[i] - b * t[i]
            m = np.abs(v - (a + b * t)) <= inl
            if best is None or m.sum() > best[2].sum():
                best = (a, b, m)
    if best is None or best[2].sum() < 3:
        return None
    a, b, m = best
    for _ in range(2):
        b, a = np.polyfit(t[m], v[m], 1)
        m = np.abs(v - (a + b * t)) <= inl
        if m.sum() < 3:
            return None
    b, a = np.polyfit(t[m], v[m], 1)
    return a, b, m


def prepare(sid, c_):
    """Load a corner window; return darkness, map mask and the live corner in window coordinates."""
    from PIL import Image
    x0, y0 = json.loads((CROPS / f"{sid}_{c_}.json").read_text())
    rgb = np.asarray(Image.open(CROPS / f"{sid}_{c_}.png").convert("RGB")) / 255.0
    L = lab_chroma(rgb)[0]
    X, Y = load_live()[sid]["corners"][c_]
    cx, cy = X - x0, Y - y0
    sx, sy = INWARD[c_]
    # "map" = ink (contours, symbols, names) minus the long straight rules; the margin holds rules and a little text only
    from scipy import ndimage as ndi
    ink = L < PRM["INK_L"]
    long_ = ndi.binary_opening(ink, np.ones((1, PRM["LONG"]))) | ndi.binary_opening(ink, np.ones((PRM["LONG"], 1)))
    long_ = ndi.binary_dilation(long_, np.ones((3, 3)), iterations=PRM["EXCL"])      # rules and their fringes: not counted either way
    mapm = ink & ~long_
    mapm = ndi.binary_dilation(mapm, ndi.generate_binary_structure(2, 1), iterations=PRM["CLOSE"])   # fill gaps between contour lines
    return dict(dark=100 - L, mapm=mapm.astype(float), valid=(~long_).astype(float), cx=cx, cy=cy, sx=sx, sy=sy, x0=x0, y0=y0)


def find_line(w, axis):
    """One edge line of a window. axis 'h': a horizontal line y = a + b x; 'v': x = a + b y.
    Returns dict(ok, why, a, b, rms, n, contrast, cands) in window coordinates."""
    p = PRM
    dark, mapm, valid = w["dark"], w["mapm"], w["valid"]
    if axis == "h":
        c0, s_in, along, a_in = w["cy"], w["sy"], w["cx"], w["sx"]
        D, Mm, V = dark, mapm, valid
    else:
        c0, s_in, along, a_in = w["cx"], w["sx"], w["cy"], w["sy"]
        D, Mm, V = dark.T, mapm.T, valid.T
    n_pos = (p["FAR"] - p["NEAR"]) // p["STEP"] + 1
    ts = [along + a_in * (p["NEAR"] + p["STEP"] * k) for k in range(n_pos)]
    lo, hi = int(c0) - p["SEARCH"], int(c0) + p["SEARCH"]
    if lo < 20 or hi > S - 20 or min(ts) < p["STRIP"] or max(ts) > S - p["STRIP"]:
        return dict(ok=False, why="window clipped")
    strips = [(int(t - p["STRIP"] / 2), int(t + p["STRIP"] / 2)) for t in ts]
    prof = np.array([D[lo:hi + 1, a:b].mean(1) for a, b in strips])        # (positions, rows)
    agg = np.median(prof, 0); base = np.median(agg)
    cands = [i for i in range(2, len(agg) - 2) if agg[i] == agg[i - 2:i + 3].max() and agg[i] - base >= p["PEAK_MIN"]]
    if not cands:
        return dict(ok=False, why="no line")
    top = max(agg[i] - base for i in cands)
    cands = [i for i in cands if agg[i] - base >= p["REL"] * top]       # rules are strong; map detail is faint

    def share(rows):
        """Map share of the band, over the pixels that are not rules; None when too little of the band is left to judge."""
        rows = [r for r in rows if 0 <= r < S]
        if not rows:
            return None
        v = sum(V[r, a:b].sum() for r in rows for a, b in strips)
        tot = len(rows) * sum(b - a for a, b in strips)
        return float(sum(Mm[r, a:b].sum() for r in rows for a, b in strips) / v) if v >= p["VALID_MIN"] * tot else None
    sc = {}
    for i in cands:
        y = lo + i
        inn = range(y + s_in * p["GAP"], y + s_in * (p["GAP"] + p["BAND"]), s_in)
        out = range(y - s_in * p["GAP"], y - s_in * (p["GAP"] + p["BAND"]), -s_in)
        si, so = share(inn), share(out)
        sc[i] = (si - so, so) if si is not None and so is not None else (-9.0, 9.0)
    cl = [dict(pos=lo + i, contrast=round(sc[i][0], 3), outside=round(sc[i][1], 3)) for i in cands]
    elig = [i for i in cands if sc[i][0] >= p["CONTRAST_MIN"] and sc[i][1] <= p["OUTSIDE_MAX"]]
    if not elig:
        why = "map runs on beyond the line" if any(sc[i][0] >= p["CONTRAST_MIN"] for i in cands) else "no map edge (low contrast)"
        return dict(ok=False, why=why, cands=cl)
    # eligible lines within MERGE px are one thick or double line (keep the one with most contrast)
    groups = []
    for i in sorted(elig, key=lambda i: -sc[i][0]):
        if all(abs(i - g) > p["MERGE"] for g in groups):
            groups.append(i)
    fits, why = [], "no fit"
    for g in groups:
        f = fit_candidate(prof, ts, lo, g, agg, base)
        if f.get("ok"):
            f["contrast"] = sc[g][0]
            fits.append(f)
        else:
            why = f["why"]
    if not fits:
        return dict(ok=False, why=why, cands=cl)
    return dict(ok=True, fits=fits, cands=cl)


def fit_candidate(prof, ts, lo, y0_, agg, base):
    """Per-profile centres of the line near y0_, then a robust straight line through them."""
    p = PRM
    pts = []
    for k, pr in enumerate(prof):
        win = slice(max(0, y0_ - p["TOL"]), y0_ + p["TOL"] + 1)
        j = win.start + int(np.argmax(pr[win]))
        bk = np.median(pr)
        if pr[j] - bk < p["PEAK_MIN"] / 2:
            continue
        ww = np.arange(j - 3, j + 4)
        ww = ww[(ww >= 0) & (ww < len(pr))]
        v = np.clip(pr[ww] - bk, 0, None)
        if v.sum() <= 0:
            continue
        pts.append((ts[k], lo + float((ww * v).sum() / v.sum())))
    if len(pts) < p["MIN_INL"]:
        return dict(ok=False, why="too few profiles see the line")
    t = np.array([q[0] for q in pts]); v = np.array([q[1] for q in pts])
    fit = ransac_line(t, v, p["INL"])
    if fit is None or fit[2].sum() < p["MIN_INL"]:
        return dict(ok=False, why="profiles do not agree on one line")
    a, b, m = fit
    rms = float(np.sqrt(np.mean((v[m] - (a + b * t[m])) ** 2)))
    if rms > p["RMS_MAX"]:
        return dict(ok=False, why="fit residual too large")
    if abs(b) > p["SLOPE_MAX"]:
        return dict(ok=False, why="tilt too large")
    return dict(ok=True, a=float(a), b=float(b), rms=rms, n=int(m.sum()), lvl=float(np.median(prof[:, y0_]) - base), base=float(base))


def runs_on(w, line, axis, cross):
    """Does this line stay dark beyond the crossing, out into the margin? (then it is a grid line, not a map edge)
    cross = (x, y) of the crossing in window coordinates."""
    p = PRM
    if axis == "h":
        D, t0, s_out = w["dark"], cross[0], -w["sx"]
    else:
        D, t0, s_out = w["dark"].T, cross[1], -w["sy"]
    thr = line["base"] + 0.5 * line["lvl"]
    hits = []
    for d in range(p["EXT_FROM"], p["EXT_TO"] + 1):
        t = int(round(t0 + s_out * d))
        r = int(round(line["a"] + line["b"] * t))
        if 3 <= t < S - 3 and 3 <= r < S - 3:
            hits.append(D[r - 1:r + 2, t].max() >= thr)
    return len(hits) >= 20 and float(np.mean(hits)) >= p["EXT_MIN"]


def find_corner(sid, c_):
    w = prepare(sid, c_)
    h, v = find_line(w, "h"), find_line(w, "v")
    out = dict(hc=h.get("cands"), vc=v.get("cands"))
    if not (h["ok"] and v["ok"]):
        out.update(ok=False, why="; ".join(f"{n}: {l['why']}" for n, l in (("h", h), ("v", v)) if not l["ok"]))
        return out
    combos = []
    for fh in h["fits"]:
        for fv in v["fits"]:
            x = (fv["a"] + fv["b"] * fh["a"]) / (1 - fv["b"] * fh["b"]); y = fh["a"] + fh["b"] * x
            combos.append((fh, fv, x, y, runs_on(w, fh, "h", (x, y)), runs_on(w, fv, "v", (x, y))))
    if len(combos) > 1:        # two or more lines bound the map: a line that runs on into the margin is a grid line, drop it
        combos = [c for c in combos if not (c[4] or c[5])]
        if len(combos) != 1:
            out.update(ok=False, why="ambiguous (two lines bound the map)")
            return out
    fh, fv, x, y, rh, rv = combos[0]
    out.update(ok=True, why="", x=float(x + w["x0"]), y=float(y + w["y0"]), rms=max(fh["rms"], fv["rms"]),
               contrast=min(fh["contrast"], fv["contrast"]), runs_on=bool(rh or rv))
    return out


def dev():
    """Development set: finder against the live corner and against Tuệ's clicks where there are some."""
    live, ck = load_live(), clicks()
    rows = []
    for sid in dev_ids():
        for c_ in CORNERS:
            r = find_corner(sid, c_)
            lx, ly = live[sid]["corners"][c_]
            row = dict(sid=sid, name=live[sid]["name"], c=c_, ok=r["ok"], why=r["why"])
            if "x" in r:
                row.update(x=r["x"], y=r["y"], dlive=float(np.hypot(r["x"] - lx, r["y"] - ly)))
                if sid in ck:
                    kx, ky = ck[sid][c_]
                    row["dclick"] = float(np.hypot(r["x"] - kx, r["y"] - ky))
            rows.append(row)
    return rows


# ---------------------------------------------------------------- audit, report, overlay
AUDIT = D / "audit.json"
FLAG_PX = 3.0
OVER_PX = 6.0


def scales_and_ground(sid):
    """Metres per pixel (east-west, north-south) from the annotation's own control points, and the lon/lat of each mask corner."""
    import math
    L = json.loads(LIVE.read_text())
    feats = L["ann"][sid]["items"][0]["body"]["features"]
    g = [(tuple(f["properties"]["resourceCoords"]), tuple(f["geometry"]["coordinates"])) for f in feats]
    live = load_live()[sid]["corners"]

    def ground(c_):
        x, y = live[c_]
        best = min(g, key=lambda q: math.hypot(q[0][0] - x, q[0][1] - y))
        return best[1] if math.hypot(best[0][0] - x, best[0][1] - y) <= 1.5 else None
    gr = {c_: ground(c_) for c_ in CORNERS}

    def metres(a, b):
        (lo1, la1), (lo2, la2) = a, b
        return math.hypot((lo2 - lo1) * 111320 * math.cos(math.radians((la1 + la2) / 2)), (la2 - la1) * 110574)
    mx, my = [], []
    for a, b in (("NW", "NE"), ("SW", "SE")):
        if gr[a] and gr[b]:
            mx.append(metres(gr[a], gr[b]) / math.hypot(live[b][0] - live[a][0], live[b][1] - live[a][1]))
    for a, b in (("NW", "SW"), ("NE", "SE")):
        if gr[a] and gr[b]:
            my.append(metres(gr[a], gr[b]) / math.hypot(live[b][0] - live[a][0], live[b][1] - live[a][1]))
    return (float(np.mean(mx)) if mx else M_PER_PX, float(np.mean(my)) if my else M_PER_PX), gr


def audit(which="all"):
    """Every live corner -> audit.json. `audit dev` or `audit heldout` runs a subset into audit-<name>.json (a trial of the report code)."""
    global AUDIT
    live = load_live()
    ids = {"all": sorted(live), "dev": dev_ids(), "heldout": heldout_ids()}[which]
    if which != "all":
        AUDIT = D / f"audit-{which}.json"
    rows = []
    for n, sid in enumerate(ids):
        (mx, my), gr = scales_and_ground(sid)
        for c_ in CORNERS:
            if not (CROPS / f"{sid}_{c_}.png").exists():
                sys.exit(f"missing crop {sid} {c_}: fetch all first")
            try:
                r = find_corner(sid, c_)
            except Exception as e:      # a window the finder cannot read is a refusal, not a crash
                r = dict(ok=False, why=f"error: {type(e).__name__}")
            lx, ly = live[sid]["corners"][c_]
            row = dict(sid=sid, name=live[sid]["name"], c=c_, live=[lx, ly], ok=r["ok"], why=r["why"], mx=mx, my=my, ground=gr[c_])
            if r["ok"]:
                dx, dy = r["x"] - lx, r["y"] - ly
                row.update(new=[r["x"], r["y"]], dx=dx, dy=dy, d_px=float(np.hypot(dx, dy)), d_m=float(np.hypot(dx * mx, dy * my)),
                           rms=r["rms"], contrast=r["contrast"], runs_on=r["runs_on"])
            rows.append(row)
        if n % 20 == 19:
            print(n + 1, "sheets", flush=True)
    AUDIT.write_text(json.dumps(rows))
    print(len(rows), "corners ->", AUDIT)


def pct(v, q):
    v = sorted(v)
    return v[min(len(v) - 1, int(q * len(v)))] if v else float("nan")


def blind_sets():
    """Sheet ids drawn or shown in the paper's 1st-edition tests. Report only."""
    W = ROOT / "work/indochine-100k"
    uu = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")
    sets = {}
    for label, f in (("ground check (first-325): sheets with clicked points", "first-325/points.json"),
                     ("grid placement test (grid-test-325): sheets with clicked points", "grid-test-325/points.json")):
        P = json.loads((W / f).read_text())["sheets"]
        sets[label] = {k for k, v in P.items() if v.get("pairs")}
    d = json.loads((W / "v3-test-325/draw.json").read_text())
    sets["corner finder v3 test (v3-test-325): the 15 drawn sheets"] = set(uu.findall(json.dumps(d["sheets"])))
    d = json.loads((W / "km-read-blind-325/draw.json").read_text())
    sets["km read blind check (km-read-blind-325): the 40 sampled sheets"] = set(uu.findall(json.dumps(d["sample"])))
    d = json.loads((W / "edge-test-325/edges.json").read_text())
    sets["edge check of the left sheets (edge-test-325): the sheet and its neighbour"] = set(uu.findall(json.dumps([{"s": e["sheet"], "n": e["nb"].get("id")} for e in d])))
    return sets


def report(which="all"):
    global AUDIT
    if which != "all":
        AUDIT = D / f"audit-{which}.json"
    rows = json.loads(AUDIT.read_text())
    live = load_live()
    out = []
    P = out.append
    n = len(rows); ans = [r for r in rows if r["ok"]]; ref = [r for r in rows if not r["ok"]]
    P(f"sheets {len(live)}; corners {n}; answered {len(ans)} ({100 * len(ans) / n:.0f}%); refused {len(ref)}")
    import collections
    why = collections.Counter()
    for r in ref:
        for part in r["why"].split(";"):
            q = part.strip()
            why[q[3:] if q[1:2] == ":" else q] += 1
    P("refusal reasons (a corner can have two): " + "; ".join(f"{k}: {v}" for k, v in why.most_common()))
    dp = [r["d_px"] for r in ans]; dm = [r["d_m"] for r in ans]
    P(f"|new - live| px: median {np.median(dp):.1f}, p90 {pct(dp, .9):.1f}, p99 {pct(dp, .99):.1f}, max {max(dp):.1f}")
    P(f"|new - live| m:  median {np.median(dm):.1f}, p90 {pct(dm, .9):.1f}, max {max(dm):.1f}")
    fl = [r for r in rows if (not r["ok"]) or r["d_px"] > FLAG_PX]
    P(f"flagged (> {FLAG_PX:.0f} px or refused): {len(fl)} corners = {sum(1 for r in ans if r['d_px'] > FLAG_PX)} moved + {len(ref)} refused;"
      f" over {OVER_PX:.0f} px: {sum(1 for r in ans if r['d_px'] > OVER_PX)}; over 10 px: {sum(1 for r in ans if r['d_px'] > 10)};"
      f" over 20 px: {sum(1 for r in ans if r['d_px'] > 20)}; over 100 m: {sum(1 for r in ans if r['d_m'] > 100)}")
    fs = sorted({r["sid"] for r in fl}); sm = sorted({r["sid"] for r in ans if r["d_px"] > FLAG_PX}); sb = sorted({r["sid"] for r in ans if r["d_px"] > OVER_PX})
    P(f"sheets with a flagged corner {len(fs)}; with a moved corner over {FLAG_PX:.0f} px {len(sm)}; over {OVER_PX:.0f} px {len(sb)}")
    P("")
    P("worst corner per sheet (answered corners, px / m), top 25:")
    worst = {}
    for r in ans:
        if r["sid"] not in worst or r["d_px"] > worst[r["sid"]]["d_px"]:
            worst[r["sid"]] = r
    for r in sorted(worst.values(), key=lambda r: -r["d_px"])[:25]:
        P(f"  {r['name']:26} {r['c']}  {r['d_px']:6.1f} px  {r['d_m']:6.0f} m   (dx {r['dx']:+.1f}, dy {r['dy']:+.1f})")
    # seams
    import math
    P("")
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
    both = [(a, b) for a, b in pairs if a["ok"] and b["ok"]]
    gap = []
    for a, b in both:
        ea = (a["dx"] * a["mx"], -a["dy"] * a["my"]); eb = (b["dx"] * b["mx"], -b["dy"] * b["my"])
        gap.append((math.hypot(ea[0] - eb[0], ea[1] - eb[1]), a, b, (ea[0] - eb[0], ea[1] - eb[1])))
    P(f"shared corner points (two sheets on one ground point within 50 m): {len(pairs)} pairs; both corners answered: {len(both)}")
    g = [x[0] for x in gap]
    if g:
        P(f"estimated live seam gap at those corners (m): median {np.median(g):.0f}, p90 {pct(g, .9):.0f}, max {max(g):.0f}; "
          f"over 50 m: {sum(1 for v in g if v > 50)}, over 100 m: {sum(1 for v in g if v > 100)}, over 200 m: {sum(1 for v in g if v > 200)}")
        for v, a, b, e in sorted(gap, key=lambda x: -x[0])[:15]:
            P(f"  {a['name']} {a['c']} / {b['name']} {b['c']}: {v:.0f} m (east {e[0]:+.0f}, north {e[1]:+.0f})")
    P("")
    # blind tests
    P("flagged sheets in the paper's 1st-edition tests (report only):")
    names = {sid: v["name"] for sid, v in live.items()}
    for label, ids in blind_sets().items():
        inn = sorted(i for i in ids if i in live)
        hit = [i for i in inn if i in fs]; hit6 = [i for i in inn if i in sb]
        P(f"  {label}: {len(inn)} live sheets; with a flagged corner {len(hit)}; with a moved corner over {OVER_PX:.0f} px {len(hit6)}"
          + (": " + ", ".join(names[i] for i in hit6) if hit6 else ""))
    txt = "\n".join(out)
    (D / ("report.txt" if which == "all" else f"report-{which}.txt")).write_text(txt + "\n")
    print(txt)


def heldout():
    """The held-out check: finder against Tuệ's clicks on the 34 sheets kept back. Run once, after the freeze commit."""
    ck = clicks(); live = load_live()
    ids = heldout_ids()
    d, nref, tot = [], 0, 0
    for sid in ids:
        for c_ in CORNERS:
            tot += 1
            r = find_corner(sid, c_)
            if not r["ok"]:
                nref += 1
                continue
            d.append(float(np.hypot(r["x"] - ck[sid][c_][0], r["y"] - ck[sid][c_][1])))
    res = dict(sheets=len(ids), corners=tot, answered=len(d), refused=nref, median=float(np.median(d)), p90=pct(d, .9), max=max(d),
               bars=dict(median_le_3=bool(np.median(d) <= 3), p90_le_6=bool(pct(d, .9) <= 6), max_le_10=bool(max(d) <= 10), answered_ge_40pct=bool(len(d) >= 0.4 * tot)))
    (D / "heldout.json").write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


def overlay(which="all"):
    n_show = 12
    from PIL import Image, ImageDraw
    rows = [r for r in json.loads((AUDIT if which == "all" else D / f"audit-{which}.json").read_text()) if r["ok"]]
    rows.sort(key=lambda r: -r["d_px"])
    half, scale = 100, 3
    tiles = []
    for r in rows[:n_show]:
        sid, c_ = r["sid"], r["c"]
        im = Image.open(CROPS / f"{sid}_{c_}.png").convert("RGB"); x0, y0 = json.loads((CROPS / f"{sid}_{c_}.json").read_text())
        mx_, my_ = (r["live"][0] + r["new"][0]) / 2, (r["live"][1] + r["new"][1]) / 2
        ox, oy = int(min(max(0, mx_ - x0 - half), S - 2 * half)), int(min(max(0, my_ - y0 - half), S - 2 * half))
        t = im.crop((ox, oy, ox + 2 * half, oy + 2 * half)).resize((2 * half * scale, 2 * half * scale), Image.LANCZOS)
        d = ImageDraw.Draw(t)
        for (x, y), col in ((r["live"], (230, 0, 0)), (r["new"], (0, 190, 0))):
            X, Y = (x - x0 - ox) * scale, (y - y0 - oy) * scale
            d.line([X - 14, Y, X + 14, Y], fill=col, width=2); d.line([X, Y - 14, X, Y + 14], fill=col, width=2)
        d.rectangle([0, 0, 2 * half * scale, 16], fill=(255, 255, 255))
        d.text((4, 2), f"{r['name']} {c_}: {r['d_px']:.0f} px, {r['d_m']:.0f} m", fill=(0, 0, 0))
        tiles.append(t)
    cols = 4
    rws = (len(tiles) + cols - 1) // cols
    W = Image.new("RGB", (cols * 2 * half * scale, rws * 2 * half * scale), "white")
    for i, t in enumerate(tiles):
        W.paste(t, ((i % cols) * 2 * half * scale, (i // cols) * 2 * half * scale))
    path = D / ("worst12.png" if which == "all" else f"worst12-{which}.png")
    W.save(path); print(path, W.size)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd in ("audit", "report", "heldout", "overlay"):
        {"audit": audit, "report": report, "heldout": heldout, "overlay": overlay}[cmd](*sys.argv[2:])
    elif cmd == "dev":
        for r in dev():
            print(f"{r['name'][:22]:22} {r['c']} {'ok ' if r['ok'] else 'REF'} live {r.get('dlive', float('nan')):6.1f} click {r.get('dclick', float('nan')):6.1f}  {r['why']}")
    if cmd == "fetch":
        live = load_live()
        a = sys.argv[2:] or ["dev"]
        ids = dev_ids() if a == ["dev"] else heldout_ids() if a == ["heldout"] else sorted(live) if a == ["all"] else a
        fetch(ids)
