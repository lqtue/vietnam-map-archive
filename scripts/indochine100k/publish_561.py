"""Publish package for the 348 second-edition sheets: annotation files and a what-changes report. Writes files only.
Run from the main checkout root, after publish_live_561.mjs:
  python3 <worktree>/scripts/indochine100k/publish_561.py
Reads the trial file serve_trial_561 serves (refined corners once adopted), publish-561-live.json, trial-check-561.json (Tue's marks), image sizes from the R2 host.
Writes <worktree>/work/indochine-100k/publish-561/{ready,held}/<map uuid>.json and publish-561-report.json.
A sheet is held when it was listed for Tue's eye (groups 0-4 of the check page) and is not marked yes, except
Kompong Som (W), which its written rule sends out on the printed grid with a note."""
import json, math, os, shutil, sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from scipy.interpolate import RBFInterpolator
HERE = Path(__file__).resolve(); ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE.parent), str(ROOT / "scripts/lib"), str(ROOT / "work/core")]
os.environ["VMA_TILES_R2"] = "1"
import georef_annotation as A
import grid_trial_561 as R
import serve_trial_561 as S
from vma_core import iiif as V
W = R.W; OUT = W / "publish-561"; SIZES = W / "publish-561-sizes.json"
KSO = "Kompong Som (W)"
OWN = {i for i, t in S.SHEETS.items() if "shift_m" in t}          # their own height shift, not the shared one
SKETCH = "Provisional sketch from 1950 air photos, placed on its printed grid. "
NOTES = {**{n: SKETCH + "Content is off by up to about 1.5 km in places." for n in S.LAOS},
         "Dak Sut (W)": SKETCH + "Content measured about 1 km off.", "Ban Keng Say (E)": SKETCH + "Content measured about 1.7 km off.",
         "Kon Plong (E)": SKETCH + "Content measured about 0.5 km off.",
         KSO: "Provisional sketch, placed on its printed grid. Content is off by about 1 km, up to 4 km on the south-east coast."}

def sizes(rows):
    done = json.loads(SIZES.read_text()) if SIZES.exists() else {}
    get = V._vma_get
    def only_r2(u, *a, **k):
        assert u.startswith("https://tiles.maparchive.vn/"), u; return get(u, *a, **k)
    V._vma_get = only_r2
    todo = [s for s in rows if s not in done]
    def one(s):
        i = V.get_image_info(rows[s]["iiif_image"].rstrip("/")); return s, [i["width"], i["height"]]
    with ThreadPoolExecutor(6) as ex: done.update(dict(ex.map(one, todo)))
    SIZES.write_text(json.dumps(done))
    print("image sizes:", len(done), "| asked now", len(todo))
    return done

def mask(sid, frame_km):
    """The printed frame as scan pixels (NW, NE, SE, SW), through the same mapping that placed the sheet."""
    M, _, _ = R.G.mapping(sid, R.placement(sid, NAME[sid])[1])
    x0, x1, y0, y1 = [v * 1000 for v in frame_km]
    return (np.array([[x0, y1], [x1, y1], [x1, y0], [x0, y0]]) - M[2]) @ np.linalg.inv(M[:2])

def warp(ann):
    """pixel -> web mercator, as the annotation asks."""
    body = ann.get("items", [ann])[0]["body"]
    px = np.array([f["properties"]["resourceCoords"] for f in body["features"]], float)
    geo = np.c_[S.MERC.transform(*np.array([f["geometry"]["coordinates"] for f in body["features"]]).T)]
    t = body.get("transformation") or {"type": "polynomial"}
    if t["type"] == "thinPlateSpline": return RBFInterpolator(px, geo, kernel="thin_plate_spline", degree=1)
    assert t["type"] == "polynomial", t
    order = t.get("options", {}).get("order", 1)
    c = px.mean(0)
    F = np.linalg.lstsq(S.basis(px, c, 3000.0, order), geo, rcond=None)[0]
    return lambda q: S.basis(q, c, 3000.0, order) @ F

def moved_m(old, new, corners):
    """Ground distance each of the same scan pixels moves: the frame corners and its centre."""
    q = np.vstack([corners, corners.mean(0)])
    a, b = warp(old)(q), warp(new)(q)
    lat = S.BACK.transform(*b.T)[1]
    return np.hypot(*(a - b).T) * np.cos(np.radians(lat))

if __name__ == "__main__":
    live = json.loads((W / "publish-561-live.json").read_text())
    L = live["sheets"]; trial = S.SHEETS
    marks = {i: m["mark"] for i, m in json.loads((Path("work/indochine-100k/trial-check-561.json")).read_text()).items() if m["trial_sha"] == S.SHA}
    NAME = {s: t["name"] for s, t in trial.items()}
    R.ON_FRAME.update(S.T561.get("on_frame", []))
    R.OWN_SHIFT.update({i: tuple(S.SHEETS[i]["shift_m"]) for i in OWN})
    if "scale_median_px" in S.T561:                 # the mask must come from the same corners as the control points
        R.use_corners({s: t["corners"] for s, t in trial.items()}, *S.T561["scale_median_px"][0], *S.T561["scale_median_px"][1])
    size = sizes({s: L[s]["row"] for s in trial})
    if OUT.exists(): shutil.rmtree(OUT)
    for d in ("ready", "ready-own", "held"): (OUT / d).mkdir(parents=True)    # ready-own needs its own --datum text
    rows = []
    for sid, t in trial.items():
        name, row, old = NAME[sid], L[sid]["row"], L[sid]["annotation"]
        w, h = size[sid]; iiif = row["iiif_image"].rstrip("/")
        m = mask(sid, t["frame_km"])
        outside = float(max(0, (-m).max(), (m[:, 0] - w).max(), (m[:, 1] - h).max()))
        m = np.clip(m, 0, [w, h])
        gcps = [(g["pixel"], g["lonlat"]) for g in t["gcps"]]
        # not polynomial(2): the site's library reads "polynomial" as first order whatever options.order says
        ann = A.annotation(iiif, w, h, gcps, m, {"type": "thinPlateSpline"})
        why = []
        if S.group(t) < 5 and marks.get(sid) != "ok" and name != KSO: why.append("not marked yes on the check page" if sid not in marks else "marked no")
        if outside > 25: why.append(f"frame runs {outside:.0f} px outside the scan")
        (OUT / ("held" if why else "ready-own" if sid in OWN else "ready") / f"{sid}.json").write_text(json.dumps(ann, ensure_ascii=False))
        r = {"sheet": sid, "name": S.NAMES.get(sid[:8], name), "status": row["status"], "live": bool(old), "held": why, "mark": marks.get(sid),
             "group": S.group(t), "moved_to_other_cell": sid[:8] in S.MOVED, "provisional": t["provisional"], "mask_outside_px": round(outside),
             "note": NOTES.get(name)}
        if old:
            declared = old.get("items", [old])[0]["target"]["source"]
            if (declared.get("width"), declared.get("height")) != (w, h): r["live_size_differs"] = [declared.get("width"), declared.get("height"), w, h]
            else:
                d = moved_m(old, ann, m)
                r["move_centre_m"], r["move_worst_corner_m"] = round(float(d[-1])), round(float(d[:-1].max()))
        rows.append(r)
    ready = [r for r in rows if not r["held"]]
    move = np.array([r["move_centre_m"] for r in ready if "move_centre_m" in r])
    summary = {"trial_sha": S.SHA, "live_read_at": live["read_at"], "sheets": len(rows), "ready": len(ready), "held": len(rows) - len(ready),
               "ready_public": sum(r["status"] == "public" for r in ready), "ready_draft_not_on_site": sum(r["status"] != "public" for r in ready),
               "ready_never_looked_at": sum(r["mark"] is None for r in ready),
               "centre_move_m": {"sheets": len(move), "median": round(float(np.median(move))), "over_1km": int((move > 1000).sum()), "over_10km": int((move > 10000).sum())},
               "held_sheets": {r["name"]: r["held"] for r in rows if r["held"]},
               "draft_sheets": sorted(r["name"] for r in rows if r["status"] != "public"),
               "other_cell": {r["name"]: {"status": r["status"], "live": r["live"], "move_centre_m": r.get("move_centre_m"), "held": bool(r["held"])} for r in rows if r["moved_to_other_cell"]},
               "over_1km_ready": {r["name"]: r["move_centre_m"] for r in sorted(ready, key=lambda r: -r.get("move_centre_m", 0)) if r.get("move_centre_m", 0) > 1000},
               "notes_proposed": {r["name"]: r["note"] for r in rows if r["note"]}}
    (W / "publish-561-report.json").write_text(json.dumps({"summary": summary, "rows": rows}, ensure_ascii=False, indent=1))
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    print("mask outside px: max", max(r["mask_outside_px"] for r in rows), "| sheets over 25 px", sum(r["mask_outside_px"] > 25 for r in rows),
          "| live size differs", sum("live_size_differs" in r for r in rows))
