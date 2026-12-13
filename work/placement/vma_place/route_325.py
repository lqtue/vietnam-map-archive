"""1st-edition run (development). Rule: ../PLAN-325.md (committed 0469b709 before any number was computed).
Inputs are cached; nothing is fetched. The cell (printed frame) still rests on Claude's reads of the corner km,
taken here from the live placement those reads produced; the local reader replaces it only after a version passes."""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
from scipy.interpolate import LinearNDInterpolator
from .record import Run
from .series import load

COMPONENT, VERSION = "route-325", "0.3.0"
REPO = Path(__file__).resolve().parents[3]
W = REPO / "work/indochine-100k"
MAIN = Path("/Users/airm1/Work/Projects/vietnam-map-archive/work/indochine-100k")
P = load("indochine-100k-1st")

def _tr():
    from pyproj import Transformer
    ll = "+proj=longlat +ellps=clrk80ign +no_defs"
    return (Transformer.from_crs(ll, P["grid"]["projection"], always_xy=True),
            Transformer.from_crs(P["grid"]["projection"], ll, always_xy=True))
FWD, INV = _tr()

def bonne(lonlat):
    a = np.asarray(lonlat, float); x, y = FWD.transform(a[..., 0], a[..., 1]); return np.stack([x, y], -1)

def fit(src, dst):
    """pixel -> metres. 3+ points: affine. 2 points: similarity (scale, rotation, shift)."""
    src = np.asarray(src, float); dst = np.asarray(dst, float)
    if len(src) >= 3:
        X = np.c_[src, np.ones(len(src))]; M = np.linalg.lstsq(X, dst, rcond=None)[0]
        return lambda p: np.c_[np.asarray(p, float), np.ones(len(p))] @ M
    zs = src[:, 0] - 1j * src[:, 1]; zd = dst[:, 0] + 1j * dst[:, 1]
    a = (zd[1] - zd[0]) / (zs[1] - zs[0]); b = zd[0] - a * zs[0]
    def f(p):
        z = a * (np.asarray(p, float)[:, 0] - 1j * np.asarray(p, float)[:, 1]) + b
        return np.c_[z.real, z.imag]
    return f

def sheets():
    L = json.loads((W / "first-325/live-after-write-2026-12-07.json").read_text())
    names = {s["id"]: s["name"] for s in L["first"]}
    audit = {}
    for a in json.loads((W / P["corners"].get("file", "corner-audit-325/audit.json")).read_text()):
        audit.setdefault(a["sid"], {})[a["c"]] = a
    cat = {}
    for f in json.loads((MAIN / "grid-325/halves.geojson").read_text())["features"]:
        if not f.get("geometry"): continue
        ring = np.array(f["geometry"]["coordinates"][0][:4]); m = bonne(ring)
        for mid in f["properties"]["map_ids"]:
            cat[mid] = (np.ptp(m[:, 0]), np.ptp(m[:, 1]), m[:, 0].min() / 1000, m[:, 1].max() / 1000)
    sh = np.array(P["compare_shift_m"])
    out = {}
    for sid, ann in L["ann"].items():
        feats = ann["items"][0]["body"]["features"]
        px = np.array([f["properties"]["resourceCoords"] for f in feats], float)
        gm = bonne([f["geometry"]["coordinates"] for f in feats]) - sh            # live, shift removed
        x0, x1 = np.round(gm[:, 0].min() / 100) * 100, np.round(gm[:, 0].max() / 100) * 100
        y0, y1 = np.round(gm[:, 1].min() / 100) * 100, np.round(gm[:, 1].max() / 100) * 100
        rect = {"NW": (x0, y1), "NE": (x1, y1), "SE": (x1, y0), "SW": (x0, y0)}
        c = cat.get(sid)
        nw = None if c is None else (round(c[2] / 37.5) * 37.5, round(c[3] / 50) * 50)
        out[sid] = dict(name=names.get(sid, sid), px=px, ground=gm + sh, rect=rect, audit=audit.get(sid, {}),
                        record=None if c is None else c[:2], record_nw=nw,
                        record_wkm=None if c is None else round(c[0] / 1000 / 37.5) * 37.5)
    return out

def place(s):
    ok = {c: a["new"] for c, a in s["audit"].items() if a.get("ok") and a.get("new")}
    if len(ok) < P["corners"]["min_corners"]: return None, ok
    cs = sorted(ok); return fit([ok[c] for c in cs], [s["rect"][c] for c in cs]), ok

CELLS = W / "cells-325.json"
TYPED_F = W / "km-type-325/score.json"
TYPED = json.loads(TYPED_F.read_text())["sheets"] if TYPED_F.exists() else {}
TYPED_ODD_F = W / "km-type-odd-325/score.json"                  # docs/research/type-odd-325.md: frame values typed by a person
TYPED_ODD = json.loads(TYPED_ODD_F.read_text())["sheets"] if TYPED_ODD_F.exists() else {}

TWIN_F = W / "twin-check-325.json"                                # docs/research/cell-rule-corpus.md: twin witness

def twin_verdict(s):
    """The 2nd-edition twin on the catalogue cell: confirm only if it beats every scored-required neighbour."""
    if not TWIN_F.exists() or not s.get("record_nw"): return "silent"
    r = json.loads(TWIN_F.read_text()).get(s["name"])
    if not r: return "silent"
    ci = round((s["record_nw"][0] * 1000 - s["rect"]["NW"][0]) / 37500); cj = round((s["record_nw"][1] * 1000 - s["rect"]["NW"][1]) / 50000)
    if abs(ci) > 1 or abs(cj) > 1: return "silent"
    sc = {k: v["score"] for k, v in r["cands"].items() if v["score"] is not None}
    key = f"{ci},{cj}"
    nb = [f"{a},{b}" for a in (ci - 1, ci, ci + 1) for b in (cj - 1, cj, cj + 1) if (a, b) != (ci, cj) and abs(a) <= 1 and abs(b) <= 1]
    if key not in sc or any(k not in sc for k in nb): return "silent"
    if all(sc[key] > sc[k] for k in nb): return "confirm"
    return "contradict" if any(sc[k] > sc[key] for k in nb) else "silent"

def checks(s, ok, med_ppk):
    sig = []
    if CELLS.exists():
        v = json.loads(CELLS.read_text()).get(s["name"], {}).get("verdict", "decline")
        tw = twin_verdict(s)
        if v == "disagree": sig.append("S15 print contradicts catalogue cell")
        elif tw == "contradict": sig.append("S15 twin contradicts catalogue cell")
        elif v == "decline" and tw == "confirm": pass                 # the twin confirms what the print could not read
        elif v == "odd frame":
            if TYPED_ODD.get(s["name"]) == "contradicts": sig.append("S15 typed print contradicts frame")
            elif TYPED_ODD.get(s["name"]) != "fixed by typing": sig.append("S15 odd frame (off-lattice km)")
        elif v != "fixed":
            t = TYPED.get(s["name"]) if TYPED else None          # docs/research/type-cells-325.md: a person typed the corner values
            if t == "contradicts": sig.append("S15 typed print contradicts catalogue cell")
            elif t != "fixed by typing":
                to = TYPED_ODD.get(s["name"])
                if to == "contradicts": sig.append("S15 typed print contradicts frame")
                elif to != "fixed by typing": sig.append("S15 cell not read")
    if len(ok) < P["checks"]["S3_min_corners"]: return ["S3 fewer than 2 corners"]
    w_km = s["rect"]["NE"][0] - s["rect"]["NW"][0]; h_km = s["rect"]["NW"][1] - s["rect"]["SW"][1]
    pts = {c: np.array(v, float) for c, v in ok.items()}
    def d(a, b): return float(np.hypot(*(pts[a] - pts[b])))
    ws = [d(a, b) for a, b in (("NW", "NE"), ("SW", "SE")) if a in pts and b in pts]
    hs = [d(a, b) for a, b in (("NW", "SW"), ("NE", "SE")) if a in pts and b in pts]
    if ws and hs:
        rec = s["record"] or (w_km, h_km)
        ratio = (np.mean(hs) / np.mean(ws)) / ((rec[1] / rec[0]) * P["checks"]["S11b_pixel_aspect"])
        if abs(ratio - 1) * 100 > P["checks"]["S11b_shape_vs_record_pct"]: sig.append("S11b shape vs record")
    if len(pts) == 4:
        pairs = [(d("NW", "NE"), d("SW", "SE")), (d("NW", "SW"), d("NE", "SE")), (d("NW", "SE"), d("NE", "SW"))]
        if max(abs(a - b) / ((a + b) / 2) for a, b in pairs) * 100 > P["checks"]["S10_opposite_sides_pct"]: sig.append("S10 opposite sides")
    ppk = [x / (w_km / 1000) for x in ws] + [x / (h_km / 1000) for x in hs]
    modes = P["checks"].get("S14_scan_px_per_km") or [med_ppk]
    if ppk and med_ppk and min(abs(np.mean(ppk) / m - 1) for m in modes) * 100 > P["checks"]["S14_px_per_km_vs_median_pct"]: sig.append("S14 scale vs edition")
    return sig

def run(root: Path) -> Run:
    R = Run(root)
    for p, role in ((W / "first-325/live-after-write-2026-12-07.json", "reference (live, Tuệ's corners)"),
                    (W / P["corners"].get("file", "corner-audit-325/audit.json"), "corners: " + P["corners"]["source"]),
                    (MAIN / "grid-325/halves.geojson", "catalogue boxes (record size)"),
                    (W / "grid-test-325/points.json", "blind points"),
                    (TYPED_F, "corner values typed by a person (type-cells-325)"),
                    (TYPED_ODD_F, "frame values of odd sheets typed by a person (type-odd-325)"),
                    (TWIN_F, "twin check against the 2nd edition (twin-check-325)")):
        R.add_input(p, role)
    from . import stage                     # PACKAGE step 4: the corner model and the cell step run as stages
    MAIN_CO = Path.home() / "Work/Projects/vietnam-map-archive"
    TRAIN_PY = str(MAIN_CO / "work/ocr/.venv-train/bin/python")
    MD = W / "corner-audit-325/model-v2"
    stage.script(R, "corners-model", "corner-finder-v2", REPO / "scripts/indochine100k/corner_model_test_325.py", REPO,
                 [MD / "corners-all.json"], [REPO, MAIN_CO], [str(MD / "train-data"), "all"], python=TRAIN_PY)
    stage.script(R, "cell", "reader-v11-sibling", Path(__file__).with_name("cell_325.py"), REPO, [CELLS], [REPO, MAIN_CO], ["gpu"])
    # a person's typed values (saved answers) scored by their rules: docs/research/type-cells-325.md, type-odd-325.md
    stage.script(R, "typed-cells", "type-cells-325-amended", REPO / "scripts/indochine100k/km_type_score_325.py", REPO, [TYPED_F], [REPO], [])
    stage.script(R, "typed-odd", "type-odd-325", REPO / "scripts/indochine100k/km_type_odd_325.py", REPO, [TYPED_ODD_F], [REPO], ["score"])
    global TYPED, TYPED_ODD
    TYPED = json.loads(TYPED_F.read_text())["sheets"]; TYPED_ODD = json.loads(TYPED_ODD_F.read_text())["sheets"]
    S = sheets(); placed = {}; to_person = {}
    ppks = []
    for sid, s in S.items():
        f, ok = place(s); s["fit"], s["ok"] = f, ok
        if f is not None and len(ok) >= 2:
            pts = {c: np.array(v, float) for c, v in ok.items()}
            w_km = (s["rect"]["NE"][0] - s["rect"]["NW"][0]) / 1000
            for a, b in (("NW", "NE"), ("SW", "SE")):
                if a in pts and b in pts: ppks.append(np.hypot(*(pts[a] - pts[b])) / w_km)
    med = float(np.median(ppks)) if ppks else None
    sh_cmp = np.array(P["compare_shift_m"])
    rows = {}
    for sid, s in S.items():
        sig = checks(s, s["ok"], med)
        harm, dev = None, None
        if s["fit"] is not None:
            live = LinearNDInterpolator(s["px"], s["ground"])
            corner_px = [s["audit"][c]["live"] for c in ("NW", "NE", "SE", "SW") if c in s["audit"]]
            probe = np.array(corner_px + [np.mean(corner_px, 0)], float)
            auto = s["fit"](probe) + sh_cmp; ref = live(probe)
            good = ~np.isnan(ref).any(1)
            dev = float(np.max(np.hypot(*(auto[good] - ref[good]).T))) if good.any() else None
            harm = dev is not None and dev > 50
        rows[s["name"]] = dict(sheet=sid, corners=len(s["ok"]), signals=sig, deviation_m=None if dev is None else round(dev, 1), harm=harm)
        if sig: to_person[s["name"]] = sig
        else: placed[s["name"]] = dict(sheet=sid, corners=len(s["ok"]), **({"cell": "twin confirms"} if json.loads(CELLS.read_text()).get(s["name"], {}).get("verdict") == "decline" and twin_verdict(s) == "confirm" else {"cell": "typed by a person"} if TYPED.get(s["name"]) == "fixed by typing" and json.loads(CELLS.read_text()).get(s["name"], {}).get("verdict") != "fixed" else {"cell": "frame typed by a person"} if TYPED_ODD.get(s["name"]) == "fixed by typing" else {}))
    out = Path(root) / "routing.json"
    out.write_text(json.dumps(dict(placed=placed, to_person=to_person, rows=rows, median_px_per_km=med), indent=1, ensure_ascii=False))
    R.add_output(out, "route", COMPONENT, VERSION); R.save()
    return R

def blind(rows: dict, S=None) -> dict:
    """Blind check (PLAN-325): median ground error on the blind sheets placed and not routed, auto vs reference."""
    S = S or sheets(); P0 = json.loads((W / "grid-test-325/points.json").read_text())["sheets"]
    sh = np.array(P["shift_m"]); out = []
    for sid, v in P0.items():
        if not v["pairs"] or sid not in S: continue
        s = S[sid]; name = s["name"]; r = rows.get(name, {})
        f, ok = place(s)
        pix = np.array([p["pixel"] for p in v["pairs"]], float)
        modern = bonne(np.array([[p["modern"][1], p["modern"][0]] for p in v["pairs"]]))
        ref = LinearNDInterpolator(s["px"], s["ground"])(pix)
        e_ref = float(np.nanmedian(np.hypot(*(modern - ref).T)))
        e_auto = None if (f is None or r.get("signals")) else float(np.median(np.hypot(*(modern - (f(pix) + sh)).T)))
        out.append(dict(name=name, corners=len(ok), routed=bool(r.get("signals")), ref_m=round(e_ref), auto_m=None if e_auto is None else round(e_auto)))
    both = [o for o in out if o["auto_m"] is not None]
    return dict(sheets=out, placed_scored=len(both),
                median_auto=float(np.median([o["auto_m"] for o in both])) if both else None,
                median_ref_same=float(np.median([o["ref_m"] for o in both])) if both else None)

def gate(routing: str) -> dict:
    d = json.loads(Path(routing).read_text()); rows = d["rows"]
    placed = [r for r in rows.values() if r["harm"] is not None]
    harmed = [r for r in placed if r["harm"]]; clean = [r for r in placed if not r["harm"]]
    caught = sum(bool(r["signals"]) for r in harmed); false = sum(bool(r["signals"]) for r in clean)
    def by(n_min, n_max):
        g = [r for r in placed if n_min <= r["corners"] <= n_max]
        return dict(sheets=len(g), harmed=sum(r["harm"] for r in g), harm_rate=round(sum(r["harm"] for r in g) / max(1, len(g)), 3),
                    routed=sum(bool(r["signals"]) for r in g))
    b = blind(rows)
    res = dict(live=len(rows), placeable=len(placed), placed_auto=len(d["placed"]), to_person=len(d["to_person"]),
               harmed=len(harmed), caught=caught, catch_share=round(caught / max(1, len(harmed)), 3),
               false_flags=false, false_share=round(false / max(1, len(clean)), 3),
               three_four=by(3, 4), two=by(2, 2), blind=dict(placed_scored=b["placed_scored"], median_auto=b["median_auto"], median_ref_same=b["median_ref_same"]),
               missed=[n for n, r in rows.items() if r["harm"] and not r["signals"]])
    ok_route = res["catch_share"] >= .8 and res["false_share"] <= .10 and (b["median_auto"] is None or b["median_auto"] - b["median_ref_same"] <= 30)
    kill_route = res["false_share"] > .2 or res["catch_share"] < .5
    t, f2 = res["three_four"], res["two"]
    kill_two = f2["sheets"] and t["sheets"] and f2["harm_rate"] > 2 * t["harm_rate"]
    res["old_rule_verdict"] = "pass" if ok_route else ("KILL" if kill_route else "FAIL")   # harm = distance from live (retired 13 Dec)
    H = json.loads((W / "harm-test-325/score.json").read_text())        # blind harm test (docs/research/harm-test-325.md), Tuệ's yes 13 Dec
    res["blind_harm"] = {k: H[k] for k in ("scored", "harmed", "wrong_cell", "median_auto", "median_live", "median_diff", "verdict")}
    res["verdict"] = H["verdict"]
    res["two_corner_fallback"] = "KILL" if kill_two else "kept"
    return res
