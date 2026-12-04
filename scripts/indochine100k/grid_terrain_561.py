"""Step 3 of docs/research/terrain-coast-561.md ('Grid placement'): the terrain fit of terrain_pool_561.py with the
pixel -> latitude/longitude mapping swapped. Local files only. Run from the main checkout root:
  python3 <worktree>/scripts/indochine100k/grid_terrain_561.py fit [--live] [--shard k of n | ids...]
  python3 <worktree>/scripts/indochine100k/grid_terrain_561.py read
fit writes <worktree>/work/indochine-100k/terrain-grid-561[.partK].json (--live prints only, as a reproduction check)."""
import glob, json, math, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve(); sys.path.insert(0, str(HERE.parent))
import terrain_pool_561 as P
import grid_place_561 as G
import grid_turn_561 as T
W, S = P.W, P.S
CELLS = G.CELLS

def mapper(sid, d, live):
    """(full scan pixel x, y) arrays -> (lon, lat); and ground metres per full pixel."""
    if live:
        import osm_check_561 as O
        M, _ = O.fit(d)
        def f(x, y):
            gx = M[0, 0] * x + M[0, 1] * y + M[0, 2]; gy = M[1, 0] * x + M[1, 1] * y + M[1, 2]
            return np.degrees(gx / O.R), np.degrees(2 * np.arctan(np.exp(gy / O.R)) - np.pi / 2)
        return f, math.hypot(M[0, 0], M[1, 0]) * math.cos(math.radians(d["wgs84"]["NW"][1]))
    M, _, scale = G.mapping(sid, G.rectangle(sid, d["name"], True))
    def f(x, y):
        return G.INV.transform(M[0, 0] * x + M[1, 0] * y + M[2, 0], M[0, 1] * x + M[1, 1] * y + M[2, 1])
    return f, scale[0]

def fit_sheet(sid, live=False):
    from PIL import Image
    from scipy import ndimage as ndi
    from matplotlib.path import Path as MP
    F, SEARCH, NULL_M = P.F, P.SEARCH, P.NULL_M
    d = json.load(open(S / f"{sid}.json"))
    ll, m_full = mapper(sid, d, live)
    rgb = np.array(Image.open(S / "terrain-561" / f"{sid}.png")); H3, W3 = rgb.shape[:2]
    mpp = F * m_full
    q = np.array([d["corners"][c] for c in ("NW", "NE", "SE", "SW")]) / F
    yy, xx = np.mgrid[0:H3, 0:W3]
    inside = ndi.binary_erosion(MP(q).contains_points(np.c_[xx.ravel(), yy.ravel()]).reshape(H3, W3), iterations=25)
    x = rgb.astype(float); rb = x[..., 0] - x[..., 2]
    bg = ndi.median_filter(rb[::2, ::2], size=15); bg = np.kron(bg, np.ones((2, 2)))[:H3, :W3]
    dd = rb - bg
    ink = float((np.abs(dd)[inside] > 20).mean() * 100)
    A = ndi.gaussian_filter(np.clip(dd, 0, None), P.SIG_DENS) - ndi.gaussian_filter(np.clip(-dd, 0, None), P.SIG_DENS)
    A[~inside] = 0
    PT = int(max(NULL_M) / mpp) + SEARCH + 3
    ys, xs = np.mgrid[-PT:H3 + PT, -PT:W3 + PT]
    lon, lat = ll(xs * F + F / 2, ys * F + F / 2)
    z = P.dem_sample(lon, lat)
    nanm = np.isnan(z); zf = np.where(nanm, 0.0, z)
    dog = ndi.gaussian_filter(zf, P.SIG_FINE) - ndi.gaussian_filter(zf, P.SIG_COARSE)
    def window(dy, dx, hh=None, h0=0):
        hh = H3 if hh is None else hh
        r0 = PT - SEARCH + dy + h0; c0 = PT - SEARCH + dx
        return dog[r0:r0 + hh + 2 * SEARCH, c0:c0 + W3 + 2 * SEARCH], nanm[r0:r0 + hh + 2 * SEARCH, c0:c0 + W3 + 2 * SEARCH], zf[r0:r0 + hh + 2 * SEARCH, c0:c0 + W3 + 2 * SEARCH]
    def metres(jx, jy, row):
        """A pixel shift at the middle of rows `row`, as metres east and north."""
        cx, cy = W3 / 2 * F, row * F
        a = ll(np.array(cx), np.array(cy)); b = ll(np.array(cx + (jx - SEARCH) * F), np.array(cy + (jy - SEARCH) * F))
        return float((b[0] - a[0]) * 111320 * math.cos(math.radians(float(a[1])))), float((b[1] - a[1]) * 110574)
    B, _, _ = window(0, 0)
    iy, ix, best = P.peak(P.ncc_surface(A, B, SEARCH), mpp)
    east, north = metres(ix, iy, H3 / 2)
    nulls = []
    for dist in NULL_M:
        for ux, uy in P.NULL_DIRS:
            dx, dy = int(round(ux * dist / mpp)), int(round(uy * dist / mpp))
            Bn, nmn, zn = window(dy, dx)
            if nmn.mean() > 0.5 or (np.percentile(zn[~nmn], 95) - np.percentile(zn[~nmn], 5) if (~nmn).any() else 0) < 50:
                continue
            nulls.append(float(P.ncc_surface(A, Bn, SEARCH).max()))
    half = {}
    for nm, (a0, a1) in (("top", (0, H3 // 2)), ("bottom", (H3 // 2, H3))):
        Bh, _, _ = window(0, 0, hh=a1 - a0, h0=a0)
        jy, jx, bh = P.peak(P.ncc_surface(A[a0:a1], Bh, SEARCH), mpp)
        e, n = metres(jx, jy, (a0 + a1) / 2)
        half[nm] = [round(e, 1), round(n, 1), round(bh, 3)]
    clon, clat = ll(np.array(W3 / 2 * F), np.array(H3 / 2 * F))
    return {"sheet": sid, "name": d.get("name"), "centre_lat": round(float(clat), 4), "centre_lon": round(float(clon), 4), "m_per_px": round(mpp, 2),
            "east_m": round(east, 1), "north_m": round(north, 1), "ncc": round(best, 3), "null_max": round(max(nulls), 3) if nulls else None,
            "n_nulls": len(nulls), "accepted": bool(nulls and best > max(nulls)), "ink_pct": round(ink, 2), "blank": ink < P.INK_BLANK,
            "top_half": half["top"], "bottom_half": half["bottom"]}

def old_rows():
    return {r["sheet"]: r for r in json.load(open(W / "terrain-pool-read-561.json"))["rows"]}

if __name__ == "__main__" and sys.argv[1] == "fit":
    args = sys.argv[2:]; live = "--live" in args; args = [a for a in args if a != "--live"]
    ids = list(old_rows()); out = W / "terrain-grid-561.json"
    if args[:1] == ["--shard"]:
        k, n = int(args[1]), int(args[2]); ids = ids[k::n]; out = W / f"terrain-grid-561.part{k}.json"
    elif args: ids = args
    done = {r["sheet"]: r for r in json.load(open(out))} if out.exists() and not live else {}
    for sid in ids:
        if sid in done: continue
        try: r = fit_sheet(sid, live)
        except Exception as e: r = {"sheet": sid, "error": f"{type(e).__name__}: {e}"[:200]}
        done[sid] = r; print(json.dumps(r), flush=True)
        if not live: out.write_text(json.dumps(list(done.values()), indent=1))
