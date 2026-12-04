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


if __name__ == "__main__":
    {"relief": relief, "fetch": fetch}[sys.argv[1]]()
