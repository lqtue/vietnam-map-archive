"""Pick test sheets for the terrain and coast witness tests by a rule fixed beforehand (docs/research/terrain-coast-561.md).
Run from the main checkout root. Reads Copernicus GLO-30 (open, no account) by windowed reads of the COG tiles.
Relief = p95 - p5 of elevation inside the sheet's rim quad (stored wgs84 corners, raw placement)."""
import json, math, sys, collections
from pathlib import Path
import numpy as np, rasterio
from rasterio.windows import from_bounds

W = Path("/Users/airm1/Work/Projects/vma-indochine/work/indochine-100k")
S = Path("work/indochine-100k")
BASE = "https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N{la:02d}_00_E{lo:03d}_00_DEM/Copernicus_DSM_COG_10_N{la:02d}_00_E{lo:03d}_00_DEM.tif"


def dem(w, s, e, n):
    """Elevation array and (w,s,e,n) for a lon/lat box, stitching 1-degree tiles."""
    las, los = range(math.floor(s), math.ceil(n)), range(math.floor(w), math.ceil(e))
    rows = []
    for la in reversed(las):
        row = []
        for lo in los:
            with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", AWS_NO_SIGN_REQUEST="YES"):
                with rasterio.open("/vsicurl/" + BASE.format(la=la, lo=lo)) as ds:
                    row.append(ds.read(1, window=from_bounds(max(w, lo), max(s, la), min(e, lo + 1), min(n, la + 1), ds.transform), boundless=False))
        h = min(a.shape[0] for a in row)
        rows.append(np.hstack([a[:h] for a in row]))
    wd = min(a.shape[1] for a in rows)
    return np.vstack([a[:, :wd] for a in rows])


def main():
    rows = []
    for f in ("osm-check-561-score.json", "osm-check-561-r2-score.json"):
        rows += json.load(open(W / f))["rows"]
    n = collections.Counter(r["sheet"] for r in rows)
    out = []
    for sid, k in n.items():
        d = json.load(open(S / f"{sid}.json"))
        ws = [d["wgs84"][q] for q in ("NW", "NE", "SE", "SW")]
        w, e = min(a[0] for a in ws), max(a[0] for a in ws)
        s_, n_ = min(a[1] for a in ws), max(a[1] for a in ws)
        z = dem(w, s_, e, n_).astype(float)
        z[z < -100] = np.nan
        out.append({"sheet": sid, "name": d.get("name"), "clicks": k, "bbox": [w, s_, e, n_],
                    "relief_p95_p5_m": round(float(np.nanpercentile(z, 95) - np.nanpercentile(z, 5)), 1),
                    "sea_share": round(float(np.mean(z <= 1)), 3)})
        print(out[-1]["name"], k, out[-1]["relief_p95_p5_m"], out[-1]["sea_share"], flush=True)
    json.dump(out, open(W / "terrain-pick-561.json", "w"), indent=1)


if __name__ == "__main__":
    main()
