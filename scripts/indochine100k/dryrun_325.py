#!/usr/bin/env python3
"""1st edition (series 325): dry run of the live change for every locally placed sheet. Writes nothing to the site.
Placement = the local one (join2_325.placements: picture px -> Bonne km, first order), moved +480 m east, -26 m north
(the shift fixed in advance, first-edition-325.md). Compared with the live annotation read by first_325_live.mjs.
Each sheet's change is the ground distance, at the 4 frame corners, between where live puts them and where the
candidate does. Annotation shape for later: 5 x 5 points through the placement, thin-plate spline.

    python3 dryrun_325.py      -> work/indochine-100k/dryrun-325/report.json"""
import json, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
import join2_325 as j2, place_grid_325 as pg, blind_561 as B

ROOT = HERE.parents[2] / "work/indochine-100k"
OUT = ROOT / "dryrun-325"
SHIFT = (480.0, -26.0)


def shift(lon, lat):
    return lon + SHIFT[0] / (111320 * np.cos(np.radians(lat))), lat + SHIFT[1] / 110574


def main():
    live = json.loads((ROOT / "first-325/live-before-write-2026-12-07.json").read_text())
    rows = {r["id"]: r for r in live["first"]}
    P = j2.placements()
    out = []
    for sid, d in P.items():
        gk = d["gk"]
        X = np.array([[g[0][0], g[0][1], 1] for g in gk], float)          # full-size px
        K = np.array([g[1] for g in gk], float)
        A = np.linalg.lstsq(X, K, rcond=None)[0]                         # px -> km
        Ai = np.linalg.lstsq(np.c_[K, np.ones(len(K))], X[:, :2], rcond=None)[0]   # km -> px
        x0, x1, y0, y1 = d["rect"]
        frame_km = np.array([[x0, y1], [x1, y1], [x1, y0], [x0, y0]])
        frame_px = np.c_[frame_km, np.ones(4)] @ Ai
        cand = np.array([shift(*pg.ll(*k)) for k in frame_km])
        r = rows[sid]
        rec = dict(id=sid, name=d["name"], status=r["status"], live_georef=bool(r["is_georeferenced"]),
                   frame_px=frame_px.round().tolist(), frame_lonlat=cand.round(6).tolist())
        ann = live["ann"].get(sid)
        if ann:
            lv = B.warp(ann)(frame_px)
            dm = np.hypot((lv[:, 0] - cand[:, 0]) * 111320 * np.cos(np.radians(cand[:, 1])), (lv[:, 1] - cand[:, 1]) * 110574)
            rec.update(change_m=[round(float(v)) for v in dm], change_median_m=round(float(np.median(dm))), change_max_m=round(float(dm.max())))
        out.append(rec)
    OUT.mkdir(exist_ok=True)
    (OUT / "report.json").write_text(json.dumps({"read_at": live["read_at"], "shift_m": SHIFT, "sheets": out}, indent=1, ensure_ascii=False))
    lv = [o for o in out if "change_m" in o]
    new = [o for o in out if "change_m" not in o]
    med = np.array([o["change_median_m"] for o in lv])
    print("sheets", len(out), "| live placed", len(lv), "| new", len(new), "| status", {s: sum(o["status"] == s for o in out) for s in {o["status"] for o in out}})
    print("change at corners on live sheets: median", np.median(med), "p90", np.percentile(med, 90), "max", med.max())
    for lim in (300, 600, 1000, 5000):
        print(f"  over {lim} m:", int((med > lim).sum()))
    for o in sorted(lv, key=lambda o: -o["change_median_m"])[:15]:
        print("  ", o["name"], o["change_median_m"], o["change_max_m"])
    unplaced = [r["name"] for r in live["first"] if r["id"] not in P]
    print("not in the dry run:", unplaced)


def sizes(sid, live):
    """full scan size: a local .size file, else the live annotation's declared size (no request)."""
    for d in ["place-61-325/pictures", "offgrid-325/pictures", "v3-test-325/pictures"]:
        f = ROOT / d / f"{sid}.size"
        if f.exists():
            return tuple(json.loads(f.read_text()))
    a = live["ann"].get(sid)
    if a:
        src = a.get("items", [a])[0]["target"]["source"]
        return src["width"], src["height"]
    return None


def package():
    """Annotation files for a later write (files only): 5 x 5 points through the placement, thin-plate spline,
    mask = printed frame. dryrun-325/package/{ready,held}/<id>.json + package-report.json."""
    import shutil
    sys.path.insert(0, str(HERE.parents[2] / "scripts/lib"))
    import georef_annotation as GA
    live = json.loads((ROOT / "first-325/live-before-write-2026-12-07.json").read_text())
    rows = {r["id"]: r for r in live["first"]}
    P = j2.placements()
    if ONLY:
        P = {k: v for k, v in P.items() if k in ONLY}
    pk = OUT / "package"
    if pk.exists():
        shutil.rmtree(pk)
    for d in ("ready", "held"):
        (pk / d).mkdir(parents=True)
    rep = []
    for sid, d in P.items():
        X = np.array([[g[0][0], g[0][1]] for g in d["gk"]], float); K = np.array([g[1] for g in d["gk"]], float)
        Ai = np.linalg.lstsq(np.c_[K, np.ones(len(K))], X, rcond=None)[0]
        x0, x1, y0, y1 = d["rect"]
        grid = [(x0 + (x1 - x0) * i / 4, y1 - (y1 - y0) * j / 4) for j in range(5) for i in range(5)]
        gcps = [(tuple(np.array([gx, gy, 1]) @ Ai), shift(*pg.ll(gx, gy))) for gx, gy in grid]
        frame = np.c_[np.array([[x0, y1], [x1, y1], [x1, y0], [x0, y0]]), np.ones(4)] @ Ai
        wh = sizes(sid, live)
        why = []
        if not wh:
            why.append("scan size unknown here")
            wh = (0, 0)
        w, h = wh
        outside = float(max(0, (-frame).max(), (frame[:, 0] - w).max(), (frame[:, 1] - h).max())) if w else 0
        if outside > 25:
            why.append(f"frame runs {outside:.0f} px outside the scan")
        ann = GA.annotation(rows[sid]["iiif_image"].rstrip("/"), w, h, gcps, np.clip(frame, 0, [w, h]), {"type": "thinPlateSpline"})
        (pk / ("held" if why else "ready") / f"{sid}.json").write_text(json.dumps(ann, ensure_ascii=False))
        r = dict(id=sid, name=d["name"], status=rows[sid]["status"], live=sid in live["ann"], held=why, mask_outside_px=round(outside))
        old = live["ann"].get(sid)
        if old:
            dec = old.get("items", [old])[0]["target"]["source"]
            if (dec.get("width"), dec.get("height")) != (w, h):
                r["live_size_differs"] = [dec.get("width"), dec.get("height"), w, h]
            q = np.vstack([frame, frame.mean(0)])
            a, b = B.warp(old)(q), B.warp(ann)(q)
            dm = np.hypot((a[:, 0] - b[:, 0]) * 111320 * np.cos(np.radians(b[:, 1])), (a[:, 1] - b[:, 1]) * 110574)
            r["move_centre_m"], r["move_worst_corner_m"] = round(float(dm[-1])), round(float(dm[:-1].max()))
        rep.append(r)
    mv = np.array([r["move_centre_m"] for r in rep if "move_centre_m" in r])
    summ = dict(read_at=live["read_at"], shift_m=SHIFT, sheets=len(rep), ready=sum(not r["held"] for r in rep),
                held={r["name"]: r["held"] for r in rep if r["held"]}, live_now=int(sum(r["live"] for r in rep)),
                added=int(sum(not r["live"] for r in rep)), live_size_differs={r["name"]: r["live_size_differs"] for r in rep if "live_size_differs" in r},
                centre_move_m=dict(median=round(float(np.median(mv))), p90=round(float(np.percentile(mv, 90))), over_1km=int((mv > 1000).sum())) if len(mv) else None,
                over_1km={r["name"]: r["move_centre_m"] for r in sorted(rep, key=lambda r: -r.get("move_centre_m", 0)) if r.get("move_centre_m", 0) > 1000})
    (OUT / "package-report.json").write_text(json.dumps({"summary": summ, "rows": rep}, indent=1, ensure_ascii=False))
    print(json.dumps(summ, indent=1, ensure_ascii=False))


ONLY = None

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "sheet22":            # one sheet after the catalogue fix -> dryrun-325/sheet22/
        ONLY, OUT = {"6b244862-b9c0-4d3c-af24-89f101c50665"}, OUT / "sheet22"
        package()
        sys.exit()
    if len(sys.argv) > 1 and sys.argv[1] == "unshifted":          # the same comparison with no shift -> dryrun-325/unshifted/
        SHIFT, OUT = (0.0, 0.0), OUT / "unshifted"
        main()
    else:
        {"report": main, "package": package}[sys.argv[1] if len(sys.argv) > 1 else "report"]()
