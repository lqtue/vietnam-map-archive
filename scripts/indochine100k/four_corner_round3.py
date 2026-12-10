#!/usr/bin/env python3
"""Four-corner rebuild, round 3 (C3): every printed frame corner at its exact Bonne grid corner (2nd edition, 348 sheets).
Rule: docs/research/four-corner-rebuild.md, section "Round 3" (committed before any C3 file was built). Local only: nothing is written to Allmaps,
Supabase, R2 or the site; no service key; georef_write.mjs is not run. Run from the repo root. Files: git-ignored work/indochine-100k/four-corner-round3/.
  python3 scripts/indochine100k/four_corner_round3.py build    -> c2/ (C3), c2v/ (C3 + Bi-Nhi (W) built despite the shape limit), c2dec/ (C3 with integer pixels), build-c3.json
  python3 scripts/indochine100k/four_corner_round3.py score    -> score.json, score-v.json, marks.json, marks-v.json (marks (a)-(d) of round 1, same code)
  python3 scripts/indochine100k/four_corner_round3.py causes   -> causes.json (why the neighbours' ground corners disagreed in the live files)
(The directory names c2, c2v, c2dec are those the round 1 scorer reads; here c2 holds C3.)"""
import json, math, os, shutil, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve()
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2] / "scripts/lib"), str(HERE.parents[2] / "work/core")]
ROOT = HERE.parents[2]
W = ROOT / "work/indochine-100k"
D = W / "four-corner-round3"
R2D = W / "four-corner-round2"
MAIN = Path(os.environ.get("MAIN_CHECKOUT_WORK", Path.home() / "Work/Projects/vietnam-map-archive/work/indochine-100k"))   # per-sheet corner json live in the main checkout
import four_corner_rebuild as F
import serve_trial_561 as S
import grid_place_561 as G0
import grid_trial_561 as R
import georef_annotation as GA

CORN = F.CORN
THRESH_KM = 0.3        # a printed value is used only within 300 m of the published edge (rule)
SIDE_IDX = {"W": 0, "E": 1, "S": 2, "N": 3}
BI_NHI = "Bi-Nhi (W)"


def setup():
    """the publish_561.py setup: trial 4f8a9adeaf0d, ON_FRAME, use_corners; sheet jsons read from the main checkout."""
    G0.sheet = lambda i: json.loads((MAIN / f"{i}.json").read_text())
    R.G.sheet = G0.sheet
    R.ON_FRAME.update(S.T561.get("on_frame", []))
    assert not R.OWN_SHIFT and not any("shift_m" in t for t in S.SHEETS.values()), "a sheet takes its own shift: C3 would need it"
    R.use_corners({s: t["corners"] for s, t in S.SHEETS.items()}, *S.T561["scale_median_px"][0], *S.T561["scale_median_px"][1])


def frame_km(sid, name, reads, log):
    """(x0, x1, y0, y1) km: the published frame; an edge takes its printed value when both ends were read, agree, and lie within 300 m of the published edge."""
    rect, why = R.rectangle(sid, name)
    fr = list(R.frame(sid, name, rect))
    r = reads.get(name)
    if r:
        vals = [c["easting_km"] if r["side"] in "WE" else c["northing_km"] for c in r["corners"].values()]
        if len(vals) == 2 and abs(vals[0] - vals[1]) <= 0.1 and abs(vals[0] - fr[SIDE_IDX[r["side"]]]) <= THRESH_KM:
            log.append(dict(name=name, side=r["side"], published=round(fr[SIDE_IDX[r["side"]]], 4), printed=vals[0], used=True))
            fr[SIDE_IDX[r["side"]]] = float(vals[0])
        else:
            log.append(dict(name=name, side=r["side"], published=round(fr[SIDE_IDX[r["side"]]], 4), printed=vals, used=False, flag=True))
    return fr, why


def to_lonlat(x_km, y_km):
    lon, lat = R.G.INV.transform(np.asarray(x_km) * 1000.0, np.asarray(y_km) * 1000.0)
    e, n = R.SHIFT
    return lon + e / (111320 * np.cos(np.radians(lat))), lat + n / 110574


def corners_pixel():
    found = F.found2()
    ans = json.loads((R2D / "round2-corners.json").read_text())["corners"]
    P, tue = {}, {}
    for sid, q in found.items():
        P[sid] = {c: list(map(float, q[c])) for c in CORN}
    for k, v in ans.items():
        if v["ed"] != 2:
            continue
        sid, c = k.split("|")
        P[sid][c] = [float(v["corner"][0]), float(v["corner"][1])]
        tue.setdefault(sid, []).append(c)
    return P, tue


def build_one(ann, P, fr, nd):
    """annotation with each corner of P on its exact grid corner; 3 x 3 control points; pixels to nd decimals (0 = integers). -> (annotation, outside px, mask px)"""
    CF = F.cf()
    iiif, w, h = CF.size_of(ann)
    n = F.grid_n(ann)
    x0, x1, y0, y1 = fr
    pxs, gcps = [], []
    for idx in range(n * n):
        i, j = idx % n, idx // n
        u, v = i / (n - 1), j / (n - 1)
        px = (1 - u) * (1 - v) * np.array(P["NW"]) + u * (1 - v) * np.array(P["NE"]) + u * v * np.array(P["SE"]) + (1 - u) * v * np.array(P["SW"])
        lon, lat = to_lonlat(x0 + u * (x1 - x0), y1 - v * (y1 - y0))
        if nd == 0:
            px = np.round(px)
        else:
            px = np.round(px, nd)
        gcps.append(((px[0], px[1]), (float(lon), float(lat))))
    mask = [tuple(np.round(P[c], nd) if nd else np.round(P[c])) for c in CORN]
    outside = float(max(0, max(-p[0] for p in mask), max(-p[1] for p in mask), max(p[0] - w for p in mask), max(p[1] - h for p in mask)))
    clipped = [(min(max(x, 0), w), min(max(y, 0), h)) for x, y in mask]
    tr = ann["items"][0]["body"].get("transformation") or {"type": "thinPlateSpline"}
    return GA.annotation(iiif, w, h, gcps, clipped, tr, ndigits=nd), outside, mask


def build():
    CF = F.cf()
    setup()
    D.mkdir(exist_ok=True)
    for name in ("c2", "c2v", "c2dec"):
        if (D / name).exists():
            shutil.rmtree(D / name)
        for d in ("ready", "held"):
            (D / name / d).mkdir(parents=True)
    reads = json.loads((D / "printed-reads.json").read_text())["reads"]
    live, names = F.load_live2()
    P, tue = corners_pixel()
    log, rows = [], []
    for sid, ann in sorted(live.items()):
        name = S.SHEETS[sid]["name"]            # the trial's name (grid_trial_561 keys its rules on it; the live row's name can differ: Cam Pha ouest (W))
        fr, why_rule = frame_km(sid, name, reads, log)
        mask = CF.mask_of(ann)
        mv = {c: (P[sid][c][0] - p[0], P[sid][c][1] - p[1]) for c, p in zip(CORN, mask)}
        row = dict(id=sid, name=names[sid], frame_km=[round(float(v), 4) for v in fr], answered=tue.get(sid, []),
                   max_move_px=round(max(math.hypot(*v) for v in mv.values()), 2))
        for tag, nd in (("c2", 2), ("c2dec", 0)):
            new, outside, nm = build_one(ann, P[sid], fr, nd)
            why = F.checks(ann, new, outside, nm, mv)
            held = bool(why)
            (D / tag / ("held" if held else "ready") / f"{sid}.json").write_text(json.dumps(new, ensure_ascii=False))
            if tag == "c2":
                row["held"] = why
                # variant: the same file, built whatever the shape check says (Bi-Nhi (W) only differs)
                (D / "c2v" / "ready" / f"{sid}.json").write_text(json.dumps(new, ensure_ascii=False))
        rows.append(row)
    (D / "build-c3.json").write_text(json.dumps(dict(rows=rows, printed_edges=log), indent=1, ensure_ascii=False))
    mp = np.array([r["max_move_px"] for r in rows])
    held = [(r["name"], r["held"]) for r in rows if r["held"]]
    summ = dict(sheets=len(rows), ready=sum(not r["held"] for r in rows), held=held, max_corner_move_px=dict(median=round(float(np.median(mp)), 2), p90=round(float(np.percentile(mp, 90)), 2), max=round(float(mp.max()), 2)),
                printed_edges=log)
    (D / "build-summary.json").write_text(json.dumps(summ, indent=1, ensure_ascii=False))
    print(json.dumps(summ, indent=1, ensure_ascii=False))


def prep_score_dir(src_c2, name):
    """a scoring directory for four_corner_rebuild.score(): c2 = the candidate, c2dec = integer-pixel C3, a and b as in round 2, the round 2 truth overrides."""
    out = D / name
    out.mkdir(exist_ok=True)
    for t in ("a", "b"):
        if not (out / t).exists():
            shutil.copytree(R2D / "rebuild" / t, out / t)
    shutil.copy(R2D / "rebuild/v2-all.json", out / "v2-all.json")
    shutil.copy(R2D / "rebuild/t-override.json", out / "t-override.json")
    for t, src in (("c2", src_c2), ("c2dec", D / "c2dec")):
        if (out / t).exists():
            shutil.rmtree(out / t)
        shutil.copytree(src, out / t)
    return out


def score():
    import four_corner_round2 as R2
    summ = json.loads((D / "build-summary.json").read_text())
    for name, src, held in (("score-main", D / "c2", summ["held"]), ("score-v", D / "c2v", [])):
        out = prep_score_dir(src, name)
        F.OUT = out
        F._WARPS.clear()
        R2.RB = out
        sc = None
        import io, contextlib
        with contextlib.redirect_stdout(io.StringIO()):
            F.score()
        sc = json.loads((out / "score.json").read_text())
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            R2.marks(sc, {"c2r": {"held": held}, "br": {"held": []}})
        (out / "marks.txt").write_text(buf.getvalue())
        print("=====", name)
        print(buf.getvalue())


def causes():
    """why two live sheets' ground corners at one printed corner disagreed: the live ground value of a corner against its exact grid corner."""
    setup()
    CF = F.cf()
    live, names = F.load_live2()
    by = {}
    for s in names:
        n = S.SHEETS[s]["name"]
        by.setdefault(n, []).append(s)
    found = F.found2()
    out = {}
    for a, ca, b, cb in (("Haut-Donnaï (E)", "SE", "Dalat (W)", "SW"), ("Tang Phloch (W)", "SE", "Trapeang Kraleng (E)", "NW"),
                         ("Lai Châu (W)", "SW", "Luân Châu", "NW"), ("Chong Kal (E)", "NW", "Chong Kal (W)", "NE")):
        rec = {}
        for nm, c in ((a, ca), (b, cb)):
            sid = by[nm][0]
            fr, why = R.frame(sid, nm, R.rectangle(sid, nm)[0]), R.rectangle(sid, nm)[1]
            kx = fr[0] if "W" in c else fr[1]
            ky = fr[3] if "N" in c else fr[2]
            ex, ey = to_lonlat(kx, ky)
            g = F.corner_ground(live[sid])[c]
            q = np.array([found[sid][k] for k in CORN], float)
            rec[nm] = dict(sid=sid[:8], rule=why, corner=c, exact_grid_km=[float(kx), float(ky)], live_control_ground_minus_exact_m=[round(float((g[0] - ex) * 111320 * np.cos(np.radians(ey))), 1), round(float((g[1] - ey) * 110574), 1)],
                           live_offset_m=round(float(np.hypot((g[0] - ex) * 111320 * np.cos(np.radians(ey)), (g[1] - ey) * 110574)), 1),
                           fourth_corner_miss_found_px=round(F.miss(list(q)), 2), fourth_corner_miss_live_px=round(F.miss(CF.mask_of(live[sid])), 2))
        ea = to_lonlat(*rec[a]["exact_grid_km"])
        eb = to_lonlat(*rec[b]["exact_grid_km"])
        rec["exact_corners_apart_m"] = round(float(F.m_between(np.array([ea]), np.array([eb]))[0]), 2)
        ga, gb = F.corner_ground(live[by[a][0]])[ca], F.corner_ground(live[by[b][0]])[cb]
        rec["live_control_grounds_apart_m"] = round(float(F.m_between(np.array([ga]), np.array([gb]))[0]), 1)
        out[f"{a} {ca} / {b} {cb}"] = rec
    (D / "causes.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    {"build": build, "score": score, "causes": causes}[sys.argv[1]]()
