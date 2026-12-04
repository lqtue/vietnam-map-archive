"""Terrain witness for one 2nd-edition sheet (docs/research/terrain-coast-561.md).
Translation-only fit of the sheet's brown ridge lines and blue drainage lines to the height map (Copernicus GLO-30).
Run from the main checkout root:
  VMA_TILES_R2=1 work/ocr/.venv/bin/python <this> fetch <sheet id> [...]   -> scan at 1/3 size in work/indochine-100k/terrain-561/
  python3 <this> fit <sheet id> [...]                                     -> terrain-fit-561.json (tracked, merged by sheet)
Frame: placement is the stored raw one (four corners, affine in Mercator). Result `east_m`, `north_m` = how far the sheet
must move, the same sign as the shared shift (about +480 east, -26 north)."""
import json, math, socket, sys
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from scipy.signal import fftconvolve
from PIL import Image

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
W = HERE.parents[2] / "work/indochine-100k"
S = Path("work/indochine-100k")
CACHE = S / "terrain-561"
F = 3            # scan reduction
SEARCH = 80      # px, translation search +-
SIG_DENS, SIG_FINE, SIG_COARSE = 2.0, 4.0, 12.0   # blur of line masks; DEM band-pass sigmas, in reduced pixels


def fetch(ids):
    sys.path.insert(0, str(HERE.parents[2] / "work/ocr/scripts"))
    import urllib3.util.connection as c
    c.allowed_gai_family = lambda: socket.AF_INET
    import iiif_tiles as T
    CACHE.mkdir(parents=True, exist_ok=True)
    for sid in ids:
        b = "https://iiif.maparchive.vn/iiif/" + sid
        info = T.get_image_info(b)
        st = {}
        im = T.fetch_crop_level0(b, 0, 0, info["width"], info["height"], info["width"] // F, stats=st, max_workers=6)
        print(sid, im.size, st, flush=True)
        im.convert("RGB").save(CACHE / f"{sid}.png")


def masks(rgb):
    hsv = np.array(Image.fromarray(rgb).convert("HSV")).astype(float)
    h, s, v = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255, hsv[..., 2] / 255
    brown = (h > 15) & (h < 45) & (s > 0.35) & (v > 0.35) & (v < 0.8)
    blue = (h > 185) & (h < 230) & (s > 0.35) & (v > 0.4)
    return brown, blue


def fit_sheet(sid):
    import osm_check_561 as O
    import terrain_pick_561 as P
    d = json.load(open(S / f"{sid}.json"))
    M, _ = O.fit(d)
    im = Image.open(CACHE / f"{sid}.png"); rgb = np.array(im)
    H3, W3 = rgb.shape[:2]
    fx = d["corners"]["NE"][0] - d["corners"]["NW"][0]
    scale = F * (math.hypot(M[0, 0], M[1, 0]))          # metres (mercator) per reduced pixel
    lat0 = d["wgs84"]["NW"][1]
    mpp = scale * math.cos(math.radians(lat0))           # ground metres per reduced pixel
    brown, blue = masks(rgb)
    # inner area only: inside the corner quad, inset
    from matplotlib.path import Path as MP
    q = np.array([d["corners"][c] for c in O.CORNERS]) / F
    yy, xx = np.mgrid[0:H3, 0:W3]
    inside = MP(q).contains_points(np.c_[xx.ravel(), yy.ravel()]).reshape(H3, W3)
    inside = ndi.binary_erosion(inside, iterations=25)
    field = ndi.gaussian_filter(brown.astype(float), SIG_DENS) - ndi.gaussian_filter(blue.astype(float), SIG_DENS)
    field[~inside] = 0
    # height map over the sheet plus a margin, resampled into the sheet pixel frame (raw placement)
    pad = SEARCH
    ys, xs = np.mgrid[-pad:H3 + pad, -pad:W3 + pad]
    gx = M[0, 0] * (xs * F + F / 2) + M[0, 1] * (ys * F + F / 2) + M[0, 2]
    gy = M[1, 0] * (xs * F + F / 2) + M[1, 1] * (ys * F + F / 2) + M[1, 2]
    lon = np.degrees(gx / O.R); lat = np.degrees(2 * np.arctan(np.exp(gy / O.R)) - np.pi / 2)
    w, e, s_, n_ = lon.min() - .01, lon.max() + .01, lat.min() - .01, lat.max() + .01
    z = P.dem(w, s_, e, n_).astype(float)
    z[z < -100] = np.nan
    z = np.where(np.isnan(z), np.nanmean(z), z)
    # the window read can differ a pixel from the box; assume a regular grid over the box we asked for
    r_i = (n_ - lat) / (n_ - s_) * (z.shape[0] - 1); c_i = (lon - w) / (e - w) * (z.shape[1] - 1)
    zr = ndi.map_coordinates(z, [r_i, c_i], order=1)
    dog = ndi.gaussian_filter(zr, SIG_FINE) - ndi.gaussian_filter(zr, SIG_COARSE)   # ridges +, valleys -
    A = field[:, :]
    def ncc(A, B):
        A0 = A - A.mean(); nA = np.sqrt((A0 ** 2).sum())
        n = A.size
        ones = np.ones_like(A)
        sB = fftconvolve(B, ones[::-1, ::-1], "valid"); sB2 = fftconvolve(B ** 2, ones[::-1, ::-1], "valid")
        num = fftconvolve(B, A0[::-1, ::-1], "valid")
        den = nA * np.sqrt(np.maximum(sB2 - sB ** 2 / n, 1e-9))
        return num / den
    def best(A, B):
        c = ncc(A, B)
        iy, ix = np.unravel_index(np.argmax(c), c.shape)
        dy, dx = iy - pad, ix - pad
        cost = 1 - c
        yy2, xx2 = np.mgrid[0:c.shape[0], 0:c.shape[1]]
        far = np.hypot(yy2 - iy, xx2 - ix) * mpp >= 200
        second = cost[far].min()
        # the placement says sheet pixel p is at ground g; the best window says it is at g shifted by (dx, -dy) px: sheet moves that far
        return dict(east_m=round(float(dx * mpp), 1), north_m=round(float(-dy * mpp), 1), ncc=round(float(c.max()), 3),
                    cost_ratio=round(float(cost[iy, ix] / second), 3))
    full = best(A, dog)
    top = best(A[:H3 // 2], dog[: H3 // 2 + 2 * pad])
    bot = best(A[H3 // 2:], dog[H3 // 2:])
    return {"sheet": sid, "name": d.get("name"), "m_per_px_reduced": round(mpp, 1), "full": full, "top_half": top, "bottom_half": bot}


def sea_mask(rgb):
    hsv = np.array(Image.fromarray(rgb).convert("HSV")).astype(float)
    h, s, v = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255, hsv[..., 2] / 255
    m = (h > 135) & (h < 165) & (s > 0.09) & (s < 0.3) & (v > 0.68) & (v < 0.88)
    m = ndi.binary_opening(m, iterations=3)
    lab, n = ndi.label(m)
    if n:
        size = ndi.sum(m, lab, range(1, n + 1))
        m = np.isin(lab, 1 + np.flatnonzero(size >= 0.01 * m.size))
    return m


def coast_sheet(sid, save_png=None):
    """Same frame and search as the terrain fit; the field is the sea mask, the target is height-map sea (z <= 0.5 m)."""
    import osm_check_561 as O
    import terrain_pick_561 as P
    from matplotlib.path import Path as MP
    d = json.load(open(S / f"{sid}.json")); M, _ = O.fit(d)
    rgb = np.array(Image.open(CACHE / f"{sid}.png")); H3, W3 = rgb.shape[:2]
    mpp = F * math.hypot(M[0, 0], M[1, 0]) * math.cos(math.radians(d["wgs84"]["NW"][1]))
    q = np.array([d["corners"][c] for c in O.CORNERS]) / F
    yy, xx = np.mgrid[0:H3, 0:W3]
    inside = ndi.binary_erosion(MP(q).contains_points(np.c_[xx.ravel(), yy.ravel()]).reshape(H3, W3), iterations=25)
    pad = SEARCH
    ys, xs = np.mgrid[-pad:H3 + pad, -pad:W3 + pad]
    gx = M[0, 0] * (xs * F + F / 2) + M[0, 1] * (ys * F + F / 2) + M[0, 2]
    gy = M[1, 0] * (xs * F + F / 2) + M[1, 1] * (ys * F + F / 2) + M[1, 2]
    lon = np.degrees(gx / O.R); lat = np.degrees(2 * np.arctan(np.exp(gy / O.R)) - np.pi / 2)
    w, e, s_, n_ = lon.min() - .01, lon.max() + .01, lat.min() - .01, lat.max() + .01
    z = P.dem(w, s_, e, n_).astype(float)
    r_i = (n_ - lat) / (n_ - s_) * (z.shape[0] - 1); c_i = (lon - w) / (e - w) * (z.shape[1] - 1)
    zs = ndi.map_coordinates(z, [r_i, c_i], order=1) <= 0.5
    # sea colour from this sheet: median colour where the height map says open sea, 1.5 km or more from any land
    # (far beyond the placement error, so the unknown offset does not matter)
    core = ndi.binary_erosion(zs, iterations=int(1500 / mpp))[pad:pad + H3, pad:pad + W3] & inside
    if core.sum() < 2000:
        return {"sheet": sid, "name": d.get("name"), "error": "no open sea 1.5 km from land in the quad"}
    col = np.median(rgb[core].reshape(-1, 3), axis=0)
    sea = (np.sqrt(((rgb.astype(float) - col) ** 2).sum(-1)) < 22) & inside
    sea = ndi.binary_closing(ndi.binary_opening(sea, iterations=2), iterations=4) & inside
    if save_png:
        o = rgb.copy(); o[sea] = (o[sea] * 0.4 + np.array([255, 0, 0]) * 0.6).astype(np.uint8)
        Image.fromarray(o).resize((W3 // 2, H3 // 2)).save(save_png)
    A = ndi.gaussian_filter(sea.astype(float), SIG_DENS)
    B = ndi.gaussian_filter(zs.astype(float), SIG_DENS)
    A = A - 0.0
    n = A.size; A0 = A - A.mean(); nA = np.sqrt((A0 ** 2).sum())
    ones = np.ones_like(A)
    sB = fftconvolve(B, ones[::-1, ::-1], "valid"); sB2 = fftconvolve(B ** 2, ones[::-1, ::-1], "valid")
    c = fftconvolve(B, A0[::-1, ::-1], "valid") / (nA * np.sqrt(np.maximum(sB2 - sB ** 2 / n, 1e-9)))
    iy, ix = np.unravel_index(np.argmax(c), c.shape)
    yy2, xx2 = np.mgrid[0:c.shape[0], 0:c.shape[1]]
    far = np.hypot(yy2 - iy, xx2 - ix) * mpp >= 200
    cost = 1 - c
    return {"sheet": sid, "name": d.get("name"), "m_per_px_reduced": round(mpp, 1), "sea_share_scan": round(float(sea.sum() / inside.sum()), 3),
            "full": dict(east_m=round(float((ix - pad) * mpp), 1), north_m=round(float(-(iy - pad) * mpp), 1), ncc=round(float(c.max()), 3),
                         cost_ratio=round(float(cost[iy, ix] / cost[far].min()), 3))}


def main():
    cmd, ids = sys.argv[1], sys.argv[2:]
    if cmd == "coast":
        out = W / "coast-fit-561.json"
        res = {r["sheet"]: r for r in json.load(open(out))} if out.exists() else {}
        for sid in ids:
            r = coast_sheet(sid, CACHE / f"{sid}.sea.png"); res[sid] = r; print(json.dumps(r), flush=True)
        json.dump(list(res.values()), open(out, "w"), indent=1)
        return
    if cmd == "fetch":
        return fetch(ids)
    out = W / "terrain-fit-561.json"
    res = {r["sheet"]: r for r in json.load(open(out))} if out.exists() else {}
    for sid in ids:
        r = fit_sheet(sid); res[sid] = r; print(json.dumps(r), flush=True)
    json.dump(list(res.values()), open(out, "w"), indent=1)


if __name__ == "__main__":
    main()
