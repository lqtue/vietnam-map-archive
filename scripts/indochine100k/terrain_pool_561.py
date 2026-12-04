"""Pooled terrain witness over the 2nd edition (docs/research/terrain-coast-561.md, step 2 and amendments).
Run from the main checkout root. Commands:
  relief            -> work/indochine-100k/terrain-relief-561.json   coarse relief (p95-p5, 8x overview) of every placed sheet
  fetch             -> scans at 1/3 size for the sheets chosen by the relief rule (VMA_TILES_R2=1, work/ocr/.venv python)
  fit [ids...]      -> work/indochine-100k/terrain-pool-561.json     one row per sheet, resumable
  read              -> the pre-set reads (pooled median, region tests, noise, clicks)"""
import csv, json, math, sys, os
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
W = HERE.parents[2] / "work/indochine-100k"
S = Path("work/indochine-100k")
DEM_DIR = S / "dem-glo30"
FAULTS = ("phu di", "ban khana", "kralanh")     # catalogue faults, tens of km out
RELIEF_MIN = 700.0   # was 300 in the plan; 300 would be 214 sheets (about double the fetch told to Tue), 700 is 130



def sheets():
    out = []
    for r in csv.DictReader(open(W / "correction-561-c-table.csv")):
        if any(f in r["name"].lower() for f in FAULTS):
            continue
        d = json.load(open(S / f"{r['sheet']}.json"))
        ws = [d["wgs84"][q] for q in ("NW", "NE", "SE", "SW")]
        out.append({"sheet": r["sheet"], "name": r["name"], "bbox": [min(a[0] for a in ws), min(a[1] for a in ws), max(a[0] for a in ws), max(a[1] for a in ws)]})
    return out


def relief():
    import rasterio
    from rasterio.windows import from_bounds
    base = "https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N{la:02d}_00_E{lo:03d}_00_DEM/Copernicus_DSM_COG_10_N{la:02d}_00_E{lo:03d}_00_DEM.tif"
    outp = W / "terrain-relief-561.json"
    done = {r["sheet"]: r for r in json.load(open(outp))} if outp.exists() else {}
    for sh in sheets():
        if sh["sheet"] in done:
            continue
        w, s, e, n = sh["bbox"]
        vals = []
        for la in range(math.floor(s), math.ceil(n)):
            for lo in range(math.floor(w), math.ceil(e)):
                loc = DEM_DIR / (base.split("/")[-1].format(la=la, lo=lo))
                src = str(loc) if loc.exists() else "/vsicurl/" + base.format(la=la, lo=lo)
                if not loc.exists():
                    continue                                  # tile not in the download list: open sea
                with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", AWS_NO_SIGN_REQUEST="YES"):
                    with rasterio.open(src) as ds:
                        win = from_bounds(max(w, lo), max(s, la), min(e, lo + 1), min(n, la + 1), ds.transform)
                        a = ds.read(1, window=win, out_shape=(max(1, int(win.height // 8)), max(1, int(win.width // 8))))
                        vals.append(a.ravel())
        if not vals:
            continue
        z = np.concatenate(vals).astype(float); z = z[z > -100]
        sh["relief_coarse_m"] = round(float(np.percentile(z, 95) - np.percentile(z, 5)), 1)
        done[sh["sheet"]] = sh
        print(sh["name"], sh["relief_coarse_m"], flush=True)
        json.dump(list(done.values()), open(outp, "w"), indent=1)


def chosen():
    r = json.load(open(W / "terrain-relief-561.json"))
    return [x for x in r if x["relief_coarse_m"] >= RELIEF_MIN]


def fetch():
    sys.path.insert(0, str(HERE.parents[2] / "work/ocr/scripts"))
    import socket
    import urllib3.util.connection as c
    c.allowed_gai_family = lambda: socket.AF_INET
    if not os.environ.get("VMA_TILES_R2"):
        sys.exit("set VMA_TILES_R2=1")
    import iiif_tiles as T
    cache = S / "terrain-561"; cache.mkdir(parents=True, exist_ok=True)
    for x in chosen():
        p = cache / f"{x['sheet']}.png"
        if p.exists():
            continue
        b = "https://iiif.maparchive.vn/iiif/" + x["sheet"]
        info = T.get_image_info(b); st = {}
        im = T.fetch_crop_level0(b, 0, 0, info["width"], info["height"], info["width"] // 3, stats=st, max_workers=6)
        if st.get("coverage", 0) < 1:
            print("coverage", x["name"], st, flush=True); continue
        im.convert("RGB").save(p); print("saved", x["name"], flush=True)


# ---- fit --------------------------------------------------------------------------------------------------------
F = 3
SEARCH = int(os.environ.get("SEARCH_PX", 80))     # +-80 px (about 2 km) for the pool; wider for the follow-up on the outliers
SIG_DENS, SIG_FINE, SIG_COARSE = 2.0, 4.0, 12.0
INK_BLANK = 6.0           # percent of inside pixels with colour difference > 20; blank (7 sheets: blank <= 3.4, drawn >= 9.2)
NULL_M = (6000, 9000, 12000)
NULL_DIRS = [(math.cos(a), math.sin(a)) for a in np.arange(8) * math.pi / 4]
_vrt = None


def dem_ds():
    global _vrt
    import rasterio
    vrt = DEM_DIR / "all.vrt"
    if not vrt.exists():
        import subprocess
        subprocess.run(["gdalbuildvrt", str(vrt)] + sorted(str(p) for p in DEM_DIR.glob("*.tif")), check=True, capture_output=True)
    if _vrt is None:
        _vrt = rasterio.open(vrt)
    return _vrt


def dem_sample(lon, lat):
    """Height at lon/lat arrays, bilinear, through the real geotransform (pixel centres at +0.5). NaN where there is no tile."""
    from scipy import ndimage as ndi
    ds = dem_ds(); t = ds.transform
    col = (lon - t.c) / t.a - 0.5; row = (lat - t.f) / t.e - 0.5
    r0, r1 = int(np.floor(row.min())) - 1, int(np.ceil(row.max())) + 2
    c0, c1 = int(np.floor(col.min())) - 1, int(np.ceil(col.max())) + 2
    from rasterio.windows import Window
    a = ds.read(1, window=Window(c0, r0, c1 - c0, r1 - r0), boundless=True, fill_value=-32768).astype(float)
    bad = a < -1000
    a[bad] = np.nan
    ok = ~np.isnan(a)
    fill = np.where(ok, a, 0.0)
    z = ndi.map_coordinates(fill, [row - r0, col - c0], order=1)
    w = ndi.map_coordinates(ok.astype(float), [row - r0, col - c0], order=1)
    z = np.where(w > 0.99, z, np.nan)
    return z


def ncc_surface(A, B, pad):
    """NCC of A (h, w) against every pad-shifted window of B (h+2pad, w+2pad); box sums from integral images."""
    from scipy.signal import fftconvolve
    h, w = A.shape
    A0 = A - A.mean(); nA = np.sqrt((A0 ** 2).sum()); n = A.size
    def box(X):
        I = np.pad(X, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
        return I[h:, w:] - I[:-h, w:] - I[h:, :-w] + I[:-h, :-w]
    sB, sB2 = box(B), box(B ** 2)
    num = fftconvolve(B, A0[::-1, ::-1], "valid")
    return num / (nA * np.sqrt(np.maximum(sB2 - sB ** 2 / n, 1e-9)))


def peak(c, mpp):
    iy, ix = np.unravel_index(np.argmax(c), c.shape)
    fy = fx = 0.0
    if 0 < iy < c.shape[0] - 1:
        m, z, p = c[iy - 1, ix], c[iy, ix], c[iy + 1, ix]; d = m - 2 * z + p
        fy = 0.5 * (m - p) / d if d < 0 else 0.0
    if 0 < ix < c.shape[1] - 1:
        m, z, p = c[iy, ix - 1], c[iy, ix], c[iy, ix + 1]; d = m - 2 * z + p
        fx = 0.5 * (m - p) / d if d < 0 else 0.0
    return iy + fy, ix + fx, float(c[iy, ix])


def fit_sheet(sid):
    import osm_check_561 as O
    from PIL import Image
    from scipy import ndimage as ndi
    from matplotlib.path import Path as MP
    d = json.load(open(S / f"{sid}.json")); M, _ = O.fit(d)
    rgb = np.array(Image.open(S / "terrain-561" / f"{sid}.png")); H3, W3 = rgb.shape[:2]
    lat0 = d["wgs84"]["NW"][1]
    mpp = F * math.hypot(M[0, 0], M[1, 0]) * math.cos(math.radians(lat0))
    q = np.array([d["corners"][c] for c in O.CORNERS]) / F
    yy, xx = np.mgrid[0:H3, 0:W3]
    inside = ndi.binary_erosion(MP(q).contains_points(np.c_[xx.ravel(), yy.ravel()]).reshape(H3, W3), iterations=25)
    x = rgb.astype(float); rb = x[..., 0] - x[..., 2]
    bg = ndi.median_filter(rb[::2, ::2], size=15); bg = np.kron(bg, np.ones((2, 2)))[:H3, :W3]
    dd = rb - bg
    ink = float((np.abs(dd)[inside] > 20).mean() * 100)
    A = ndi.gaussian_filter(np.clip(dd, 0, None), SIG_DENS) - ndi.gaussian_filter(np.clip(-dd, 0, None), SIG_DENS)
    A[~inside] = 0
    PT = int(max(NULL_M) / mpp) + SEARCH + 3
    ys, xs = np.mgrid[-PT:H3 + PT, -PT:W3 + PT]
    gx = M[0, 0] * (xs * F + F / 2) + M[0, 1] * (ys * F + F / 2) + M[0, 2]
    gy = M[1, 0] * (xs * F + F / 2) + M[1, 1] * (ys * F + F / 2) + M[1, 2]
    lon = np.degrees(gx / O.R); lat = np.degrees(2 * np.arctan(np.exp(gy / O.R)) - np.pi / 2)
    z = dem_sample(lon, lat)
    nanm = np.isnan(z)
    zf = np.where(nanm, 0.0, z)
    dog = ndi.gaussian_filter(zf, SIG_FINE) - ndi.gaussian_filter(zf, SIG_COARSE)
    def window(dy, dx, hh=None, h0=0):
        hh = H3 if hh is None else hh
        r0 = PT - SEARCH + dy + h0; c0 = PT - SEARCH + dx
        return dog[r0:r0 + hh + 2 * SEARCH, c0:c0 + W3 + 2 * SEARCH], nanm[r0:r0 + hh + 2 * SEARCH, c0:c0 + W3 + 2 * SEARCH], zf[r0:r0 + hh + 2 * SEARCH, c0:c0 + W3 + 2 * SEARCH]
    B, nm, _ = window(0, 0)
    c = ncc_surface(A, B, SEARCH)
    iy, ix, best = peak(c, mpp)
    east, north = (ix - SEARCH) * mpp, -(iy - SEARCH) * mpp
    nulls = []
    for dist in NULL_M:
        for ux, uy in NULL_DIRS:
            dx, dy = int(round(ux * dist / mpp)), int(round(uy * dist / mpp))
            Bn, nmn, zn = window(dy, dx)
            if nmn.mean() > 0.5 or (np.percentile(zn[~nmn], 95) - np.percentile(zn[~nmn], 5) if (~nmn).any() else 0) < 50:
                continue                                    # mostly sea or flat: not a fair null
            nulls.append(float(ncc_surface(A, Bn, SEARCH).max()))
    half = {}
    for nm_, (a0, a1) in (("top", (0, H3 // 2)), ("bottom", (H3 // 2, H3))):
        Bh, _, _ = window(0, 0, hh=a1 - a0, h0=a0)
        ch = ncc_surface(A[a0:a1], Bh, SEARCH); jy, jx, bh = peak(ch, mpp)
        half[nm_] = [round((jx - SEARCH) * mpp, 1), round(-(jy - SEARCH) * mpp, 1), round(bh, 3)]
    clat = float(np.mean([d["wgs84"][k][1] for k in d["wgs84"]])); clon = float(np.mean([d["wgs84"][k][0] for k in d["wgs84"]]))
    return {"sheet": sid, "name": d.get("name"), "centre_lat": round(clat, 4), "centre_lon": round(clon, 4), "m_per_px": round(mpp, 2),
            "east_m": round(float(east), 1), "north_m": round(float(north), 1), "ncc": round(best, 3),
            "null_max": round(max(nulls), 3) if nulls else None, "n_nulls": len(nulls),
            "accepted": bool(nulls and best > max(nulls)), "ink_pct": round(ink, 2), "blank": ink < INK_BLANK,
            "top_half": half["top"], "bottom_half": half["bottom"]}


def fit(ids):
    outp = W / f"terrain-pool-561{os.environ.get('TAG', '')}.json"
    shard = os.environ.get("SHARD")
    if shard:
        outp = W / f"terrain-pool-561{os.environ.get('TAG', '')}.part{shard}.json"
    done = {r["sheet"]: r for r in json.load(open(outp))} if outp.exists() else {}
    todo = ids or [x["sheet"] for x in chosen() if (S / "terrain-561" / f"{x['sheet']}.png").exists()]
    if shard:
        k, n = map(int, shard.split("of")); todo = todo[k::n]
    for sid in todo:
        if sid in done:
            continue
        r = fit_sheet(sid); done[sid] = r; print(json.dumps(r), flush=True)
        json.dump(list(done.values()), open(outp, "w"), indent=1)


# ---- read -------------------------------------------------------------------------------------------------------
DESIGN = ("Nong-Het (W)", "Saravane (E)", "Muong Het (W)")
HANOI = (105.835, 21.033)                    # origin of the network (Belvedere), lon, lat
SHARED_E, SHARED_N = 480.0, -26.0
M_PER_ARCSEC_EQ = 6378137 * math.pi / 180 / 3600


def read():
    import glob, collections, statistics as st
    rows = {}
    for f in [W / "terrain-pool-561.json"] + sorted(glob.glob(str(W / "terrain-pool-561.part*.json"))):
        if Path(f).exists():
            for r in json.load(open(f)):
                rows[r["sheet"]] = r
    rows = list(rows.values())
    rng = np.random.default_rng(20261204)
    def boot(v, n=5000):
        v = np.asarray(v, float); m = [np.median(rng.choice(v, len(v))) for _ in range(n)]
        return [round(float(np.median(v)), 2), round(float(np.percentile(m, 2.5)), 2), round(float(np.percentile(m, 97.5)), 2)]
    for r in rows:
        r["east_arcsec"] = r["east_m"] / (M_PER_ARCSEC_EQ * math.cos(math.radians(r["centre_lat"])))
        dx = (r["centre_lon"] - HANOI[0]) * math.cos(math.radians(HANOI[1])) * 111.32; dy = (r["centre_lat"] - HANOI[1]) * 110.57
        r["dist_km"] = math.hypot(dx, dy); r["bearing"] = math.atan2(dx, dy)
    acc = [r for r in rows if r["accepted"]]
    out = {"fitted": len(rows), "accepted": len(acc), "accepted_drawn": sum(not r["blank"] for r in acc),
           "blank_flagged": sum(r["blank"] for r in rows), "not_accepted": sorted(r["name"] for r in rows if not r["accepted"])}
    def pooled(sel, tag):
        if len(sel) < 3:
            return
        out[tag] = {"n": len(sel), "east_m": boot([r["east_m"] for r in sel]), "north_m": boot([r["north_m"] for r in sel]),
                    "east_arcsec": boot([r["east_arcsec"] for r in sel])}
    pooled(acc, "pooled_all_accepted"); pooled([r for r in acc if r["name"] not in DESIGN], "pooled_without_design")
    pooled([r for r in acc if not r["blank"]], "pooled_drawn_only")
    # noise of one sheet's fit, from half-to-half differences
    hd = [(r["top_half"][0] - r["bottom_half"][0]) / 2 for r in acc]
    noise = float(np.std(hd, ddof=1)) if len(hd) > 2 else None
    spread = float(1.4826 * np.median(np.abs(np.array([r["east_m"] for r in acc]) - np.median([r["east_m"] for r in acc])))) if acc else None
    out["noise_one_sheet_m"] = round(noise, 1) if noise else None
    out["between_sheet_spread_m_mad"] = round(spread, 1) if spread else None
    out["spread_over_noise"] = round(spread / noise, 2) if noise and spread else None
    # region: east (arc-seconds) on distance and bearing from the Hanoi origin
    if len(acc) >= 10:
        X = np.c_[np.ones(len(acc)), [r["dist_km"] / 100 for r in acc], [math.cos(r["bearing"]) for r in acc], [math.sin(r["bearing"]) for r in acc]]
        for ykey in ("east_arcsec", "north_m"):
            y = np.array([r[ykey] for r in acc]); b = np.linalg.lstsq(X, y, rcond=None)[0]
            bs = []
            for _ in range(2000):
                i = rng.integers(0, len(y), len(y)); bs.append(np.linalg.lstsq(X[i], y[i], rcond=None)[0])
            bs = np.array(bs)
            out["region_" + ykey] = {n: [round(float(b[k]), 3), round(float(np.percentile(bs[:, k], 2.5)), 3), round(float(np.percentile(bs[:, k], 97.5)), 3)]
                                     for k, n in enumerate(("intercept", "per_100km", "cos_bearing", "sin_bearing"))}
    # clicks
    import collections as C
    by = C.defaultdict(list)
    for f in ("osm-check-561-score.json", "osm-check-561-r2-score.json"):
        for x in json.load(open(W / f))["rows"]:
            by[x["sheet"]].append(x)
    cl = []
    for r in acc:
        v = by.get(r["sheet"])
        if not v:
            continue
        k = len(v); ce, cn = -st.mean(x["de"] for x in v), -st.mean(x["dn"] for x in v)
        cl.append({"name": r["name"], "k": k, "fit": [r["east_m"], r["north_m"]], "clicks": [round(ce), round(cn)],
                   "fit_vs_clicks": round(math.hypot(r["east_m"] - ce, r["north_m"] - cn)), "tol": round(460 / math.sqrt(k)),
                   "shared_vs_clicks": round(math.hypot(SHARED_E - ce, SHARED_N - cn))})
    out["clicks"] = cl
    out["clicks_agree"] = sum(c["fit_vs_clicks"] <= c["tol"] for c in cl)
    out["fit_closer_than_shared"] = sum(c["fit_vs_clicks"] < c["shared_vs_clicks"] for c in cl)
    json.dump({"summary": out, "rows": rows}, open(W / "terrain-pool-read-561.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    cmd = sys.argv[1]
    {"relief": relief, "fetch": fetch, "read": read}.get(cmd, lambda: fit(sys.argv[2:]))()
