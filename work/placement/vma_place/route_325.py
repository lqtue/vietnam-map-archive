"""1st-edition run (development). Rule: ../PLAN-325.md (committed 0469b709 before any number was computed).
Inputs are cached; nothing is fetched. Since 0.5.0 the frame (ground km of the four corners) is computed from the
sheet's own evidence: the catalogue cell where the print, the twin or a typed value confirms it, or the typed frame
values of an odd sheet; otherwise no frame and the sheet goes to a person (docs/research/frame-own-325.md, committed
before any number). The live placement is read only to compare (`rect_live`, `ground`, `px`) and as the basis the
twin file was fitted around."""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
from scipy.interpolate import LinearNDInterpolator
from . import reasons
from .record import Run
from .series import load

COMPONENT, VERSION = "route-325", "0.6.0"      # 0.3: twin witness; 0.4: one reason vocabulary; 0.5: frame from the sheet's own evidence; 0.6: twin score floor
from .paths import MW, W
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
    for f in json.loads((MW / "grid-325/halves.geojson").read_text())["features"]:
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
        rect_live = {"NW": (x0, y1), "NE": (x1, y1), "SE": (x1, y0), "SW": (x0, y0)}     # comparison only (frame-own-325.md)
        c = cat.get(sid)
        nw = None if c is None else (round(c[2] / 37.5) * 37.5, round(c[3] / 50) * 50)
        out[sid] = dict(name=names.get(sid, sid), px=px, ground=gm + sh, rect_live=rect_live, audit=audit.get(sid, {}),
                        record=None if c is None else c[:2], record_nw=nw,
                        record_wkm=None if c is None else round(c[0] / 1000 / 37.5) * 37.5)
    for s in out.values():
        s["rect"], s["frame_source"] = own_frame(s)
    return out

def _json(path):
    return json.loads(Path(path).read_text()) if Path(path).exists() else {}

def catalogue_frame(s):
    """The catalogue cell on the 37.5 x 50 km lattice (frame-own-325.md, source a)."""
    if s.get("record_nw") is None: return None
    x0, y1 = s["record_nw"][0] * 1000, s["record_nw"][1] * 1000
    x1, y0 = x0 + (s["record_wkm"] or 37.5) * 1000, y1 - 50000
    return {"NW": (x0, y1), "NE": (x1, y1), "SE": (x1, y0), "SW": (x0, y0)}

def typed_frame(s):
    """Frame from the values a person typed at an odd sheet's corners (frame-own-325.md, source b); None if the print does not
    give both edges of both axes. Values are unsigned: the sign of an axis comes from the order of its two edge values."""
    from itertools import product
    D = W / "km-type-odd-325"
    if not (D / "key.json").exists(): return None
    key = json.loads((D / "key.json").read_text()); ans = {a["i"]: a for a in json.loads((D / "answers.json").read_text())}
    t = {}
    for k in key:
        a = ans.get(k["i"], {})
        if k["kind"] == "sample" and k["name"] == s["name"] and a.get("status") == "typed" and a.get("vals") and len(a["vals"]) == 2:
            t[k["corner"]] = a["vals"]
    cs = sorted(t); sols = set()
    for orders in product((0, 1), repeat=len(cs)):
        xy = {c: (t[c][o], t[c][1 - o]) for c, o in zip(cs, orders)}
        def edge(names, ax):
            v = [abs(xy[c][ax]) for c in names if c in xy]
            return None if not v or max(v) - min(v) > 0.5 else v[0]
        xw, xe, yn, ys = edge(("NW", "SW"), 0), edge(("NE", "SE"), 0), edge(("NW", "NE"), 1), edge(("SW", "SE"), 1)
        bad = any(c in xy for c in ("NW", "SW")) and xw is None or any(c in xy for c in ("NE", "SE")) and xe is None \
            or any(c in xy for c in ("NW", "NE")) and yn is None or any(c in xy for c in ("SW", "SE")) and ys is None
        if bad or None in (xw, xe, yn, ys) or abs(xw - xe) < .5 or abs(yn - ys) < .5: continue
        sols.add((xw, xe, yn, ys))
    if not sols: return None
    if len(sols) > 1:                                   # whole-sheet swap: the sheet's own pixels say which way it is
        pts = {c: np.array(a["new"], float) for c, a in s["audit"].items() if a.get("ok") and a.get("new")}
        hs = [np.hypot(*(pts[a] - pts[b])) for a, b in (("NW", "NE"), ("SW", "SE")) if a in pts and b in pts]
        vs = [np.hypot(*(pts[a] - pts[b])) for a, b in (("NW", "SW"), ("NE", "SE")) if a in pts and b in pts]
        if not hs or not vs: return None
        pa = np.mean(hs) / np.mean(vs)
        sc = sorted((abs(np.log((abs(x[0] - x[1]) / abs(x[2] - x[3])) / pa)), x) for x in sols)
        if sc[1][0] - sc[0][0] < .1: return None
        sols = {sc[0][1]}
    xw, xe, yn, ys = sols.pop()
    sx = -1 if xw > xe else 1; sy = 1 if yn > ys else -1
    x0, x1, y1, y0 = sx * xw * 1000, sx * xe * 1000, sy * yn * 1000, sy * ys * 1000
    return {"NW": (x0, y1), "NE": (x1, y1), "SE": (x1, y0), "SW": (x0, y0)}

def own_frame(s):
    """(frame, source). First match wins; no live placement here (frame-own-325.md)."""
    cells = _json(CELLS); v = cells.get(s["name"], {}).get("verdict")
    if v == "fixed": return catalogue_frame(s), "catalogue cell (print)"
    if v == "decline" and twin_verdict(s) == "confirm": return catalogue_frame(s), "catalogue cell (twin)"
    if v != "fixed" and TYPED.get(s["name"]) == "fixed by typing": return catalogue_frame(s), "catalogue cell (typed)"
    if TYPED_ODD.get(s["name"]) == "fixed by typing": return typed_frame(s), "typed frame values"
    return None, None

def place(s):
    ok = {c: a["new"] for c, a in s["audit"].items() if a.get("ok") and a.get("new")}
    if len(ok) < P["corners"]["min_corners"] or s["rect"] is None: return None, ok
    cs = sorted(ok); return fit([ok[c] for c in cs], [s["rect"][c] for c in cs]), ok

CELLS = W / "cells-325.json"
TYPED_F = W / "km-type-325/score.json"
TYPED = json.loads(TYPED_F.read_text())["sheets"] if TYPED_F.exists() else {}
TYPED_ODD_F = W / "km-type-odd-325/score.json"                  # docs/research/type-odd-325.md: frame values typed by a person
TYPED_ODD = json.loads(TYPED_ODD_F.read_text())["sheets"] if TYPED_ODD_F.exists() else {}

TWIN_FLOOR = 0.0788
TWIN_F = W / "twin-check-325.json"                                # docs/research/cell-rule-corpus.md: twin witness

def twin_verdict(s):
    """The 2nd-edition twin on the catalogue cell: confirm only if it beats every scored-required neighbour."""
    if not TWIN_F.exists() or not s.get("record_nw"): return "silent"
    r = json.loads(TWIN_F.read_text()).get(s["name"])
    if not r: return "silent"
    # the twin file's candidates are offsets from the frame it was fitted around (the live-derived one, rect_live):
    # the index of the catalogue cell is its offset from that basis, whatever frame the run now computes
    if r.get("basis") == "catalogue": ci = cj = 0                 # refit v2: candidates are around the catalogue cell itself
    else: ci = round((s["record_nw"][0] * 1000 - s["rect_live"]["NW"][0]) / 37500); cj = round((s["record_nw"][1] * 1000 - s["rect_live"]["NW"][1]) / 50000)
    if abs(ci) > 1 or abs(cj) > 1: return "silent"
    sc = {k: v["score"] for k, v in r["cands"].items() if v["score"] is not None}
    key = f"{ci},{cj}"
    nb = [f"{a},{b}" for a in (ci - 1, ci, ci + 1) for b in (cj - 1, cj, cj + 1) if (a, b) != (ci, cj) and abs(a) <= 1 and abs(b) <= 1]
    nbs = [k for k in nb if k in sc]; own = sc.get(key)
    # score floor (docs/research/twin-check-325.md, amendment 14 Dec): F = highest wrong-cell score on development sheets + 0.005
    if own is not None and own >= TWIN_FLOOR and len(nbs) >= 5 and all(own > sc[k] for k in nbs): return "confirm"
    if any(sc[k] >= TWIN_FLOOR and (own is None or sc[k] > own) for k in nbs): return "contradict"
    return "silent"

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
    if s["rect"] is None: sig.append("S17 no frame of its own")        # frame-own-325.md (c); S10 and S11b need no frame
    w_km = h_km = None
    if s["rect"] is not None:
        w_km = s["rect"]["NE"][0] - s["rect"]["NW"][0]; h_km = s["rect"]["NW"][1] - s["rect"]["SW"][1]
    pts = {c: np.array(v, float) for c, v in ok.items()}
    def d(a, b): return float(np.hypot(*(pts[a] - pts[b])))
    ws = [d(a, b) for a, b in (("NW", "NE"), ("SW", "SE")) if a in pts and b in pts]
    hs = [d(a, b) for a, b in (("NW", "SW"), ("NE", "SE")) if a in pts and b in pts]
    rec = s["record"] or ((w_km, h_km) if w_km else None)
    if ws and hs and rec is not None:
        ratio = (np.mean(hs) / np.mean(ws)) / ((rec[1] / rec[0]) * P["checks"]["S11b_pixel_aspect"])
        if abs(ratio - 1) * 100 > P["checks"]["S11b_shape_vs_record_pct"]: sig.append("S11b shape vs record")
    if len(pts) == 4:
        pairs = [(d("NW", "NE"), d("SW", "SE")), (d("NW", "SW"), d("NE", "SE")), (d("NW", "SE"), d("NE", "SW"))]
        if max(abs(a - b) / ((a + b) / 2) for a, b in pairs) * 100 > P["checks"]["S10_opposite_sides_pct"]: sig.append("S10 opposite sides")
    ppk = [] if w_km is None else [x / (w_km / 1000) for x in ws] + [x / (h_km / 1000) for x in hs]     # S14 needs the frame
    modes = P["checks"].get("S14_scan_px_per_km") or [med_ppk]
    if ppk and med_ppk and min(abs(np.mean(ppk) / m - 1) for m in modes) * 100 > P["checks"]["S14_px_per_km_vs_median_pct"]: sig.append("S14 scale vs edition")
    return sig

def run(root: Path) -> Run:
    """Old entry point: the one runner with this series' profile."""
    from . import pipeline
    return pipeline.run(root, P)


def route(R: Run, root: Path, profile: dict) -> None:
    """After the stages: load the typed scores, check every sheet, write routing.json. The pipeline saves the record."""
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
        fr = None if s["rect"] is None else dict(source=s["frame_source"], km=[round(s["rect"]["NW"][0] / 1000, 1), round(s["rect"]["NE"][0] / 1000, 1),
                                                    round(s["rect"]["SW"][1] / 1000, 1), round(s["rect"]["NW"][1] / 1000, 1)],
                                              max_vs_live_km=round(max(float(np.hypot(*(np.array(s["rect"][c]) - np.array(s["rect_live"][c])))) for c in s["rect"]) / 1000, 2))
        rows[s["name"]] = dict(sheet=sid, corners=len(s["ok"]), signals=sig, deviation_m=None if dev is None else round(dev, 1), harm=harm, frame=fr)
        if sig: to_person[s["name"]] = reasons.to_person(sig)
        else:
            v = json.loads(CELLS.read_text()).get(s["name"], {}).get("verdict")
            cell = ("twin confirms" if v == "decline" and twin_verdict(s) == "confirm"
                    else "typed by a person" if TYPED.get(s["name"]) == "fixed by typing" and v != "fixed"
                    else "frame typed by a person" if TYPED_ODD.get(s["name"]) == "fixed by typing" else None)
            placed[s["name"]] = dict(sheet=sid, corners=len(s["ok"]), **({"cell": cell} if cell else {}), how=reasons.how(cell))
    out = Path(root) / "routing.json"
    out.write_text(json.dumps(dict(placed=placed, to_person=to_person, rows=rows, median_px_per_km=med), indent=1, ensure_ascii=False))
    R.add_output(out, "route", COMPONENT, VERSION)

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
