#!/usr/bin/env python3
"""Read truth from each GeoPDF per the rule: NEATLINE pixel corners (via the GCP geotransform), XMP value corners,
metres per pixel. Writes work/l7014-gates/truth.json. Also flags no-truth sheets (rule, Truth item 5).
Run from the repo root:  python3 -I scripts/l7014_gates/truth.py <sheet> ..."""
import json, math, re, sys
from pathlib import Path
sys.path.insert(0, "scripts/l7014")
from osgeo import gdal
import l7014_neatline as N
gdal.UseExceptions()
W = Path("work/l7014-gates")


def read(pdf):
    ds = gdal.Open(str(pdf))
    gcps = ds.GetGCPs() or []
    gt = ds.GetGeoTransform(can_return_null=True) or gdal.GCPsToGeoTransform(gcps)
    t = N.truth(pdf)
    xm = N.xmp_corners(ds)   # (ll_long, ll_lat, ur_long, ur_lat), degrees
    out = {"W": ds.RasterXSize, "H": ds.RasterYSize, "why": []}
    if not gt: out["why"].append("no geotransform")
    if not t: out["why"].append("neatline < 4 vertices or missing")
    if not xm: out["why"].append("xmp corners missing")
    if not gcps: out["why"].append("no control points (the XMP check needs them)")
    if out["why"]:
        return out
    out["mpp"] = (abs(gt[1]) + abs(gt[5])) / 2
    out["mpp_xy"] = [abs(gt[1]), abs(gt[5])]
    out["neatline_px"] = {k: list(v) for k, v in t.items()}
    out["xmp"] = {"ll_long": xm[0], "ll_lat": xm[1], "ur_long": xm[2], "ur_lat": xm[3]}
    # Rule, Truth item 5: XMP corners vs the control-point corners, compared in the sheet's own coordinates.
    # Each GCP is turned into lon/lat in the GCP CRS's own geographic system (no datum shift); each XMP corner is
    # matched to the nearest GCP; the check is the largest lon or lat difference, in arc-minutes.
    from osgeo import osr
    srs = ds.GetGCPProjection() or ds.GetProjection()
    s = osr.SpatialReference(); s.ImportFromWkt(srs); s.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    g = s.CloneGeogCS(); g.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    ct = osr.CoordinateTransformation(s, g)
    pts = [ct.TransformPoint(c.GCPX, c.GCPY)[:2] for c in gcps]
    out["gcp_ll"] = pts
    exp = {"NW": (xm[0], xm[3]), "NE": (xm[2], xm[3]), "SE": (xm[2], xm[1]), "SW": (xm[0], xm[1])}
    worst = 0.0
    for k, (lo, la) in exp.items():
        d = min(max(abs(p[0] - lo), abs(p[1] - la)) * 60 for p in pts)
        out.setdefault("xmp_vs_gcp_arcmin", {})[k] = d
        worst = max(worst, d)
    out["xmp_vs_gcp_maxdiff_arcmin"] = worst
    if worst > 0.01 + 1e-6:   # 1e-6 arcmin of float noise allowed (one sheet sat at 0.0100000)
        out["why"].append(f"xmp vs control points differ {worst:.4f} arcmin")
    return out


if __name__ == "__main__":
    f = W / "truth.json"
    res = json.loads(f.read_text()) if f.exists() else {}
    for s in (sys.argv[1:] or json.loads((W / "draw.json").read_text())["sample"]):
        res[s] = read(W / "pdf" / f"{s}.pdf")
        r = res[s]
        print(s, r.get("why"), r.get("xmp_vs_gcp_maxdiff_arcmin"), r.get("mpp"), flush=True)
    f.write_text(json.dumps(res, indent=1))
