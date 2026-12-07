#!/usr/bin/env python3
"""1st edition (series 325): the 12 not placed. Rule: place-61-325.md ('The 12 not placed'). Local only.

    python3 rest12_325.py find     # v3 (as tested) + snap on the 9 without frame clicks -> rest12/found.json
    python3 rest12_325.py eye      # eye check page, port 8819 (offgrid_325's page)
    python3 rest12_325.py click    # corner clicks for the rest, port 8818 (v3_test_325's page)"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v3_test_325 as vt
import offgrid_325 as og
import frame_snap_325 as fs

ROOT = vt.ROOT
W = ROOT / "place-61-325"
R = ROOT / "rest12"
NINE = ["Ron (W)", "Vang - Vieng (W)", "Phu - Diên (E)", "Ban Sot (E)", "Stung - Treng (W)", "Ke-Bang (W)",
        "Vang - Vieng (E)", "Kralanh (E)", "Xieng - Thouang (E)"]


STEPPED = ["Vang - Vieng (W)"]      # frame steps out: Tuệ clicks every corner where it turns (7 December)


def nine():
    L = {o["name"]: o for o in json.loads((W / "list.json").read_text())}
    return [dict(sheet=L[n]["id"], name=n, half=L[n].get("half")) for n in NINE]


def find():
    import frame_finder_325 as v1
    import frame_finder2_325 as v2
    import frame_finder3_325 as v3
    C = json.loads((W / "points.json").read_text())["sheets"]
    ex = {c: [] for c in vt.CORNERS}
    # the same 51 exemplars as the test (clicked sheets in place-61-325/points.json)
    for j in [s for s, r in C.items() if len(r.get("frame", {})) == 4]:
        im = np.asarray(Image.open(W / "pictures" / f"{j}.jpg").convert("L"), float)
        d = np.clip(np.median(im) - im, 0, None)
        for c in vt.CORNERS:
            p = v2.patch(d, *C[j]["frame"][c], 30)
            if p is not None:
                ex[c].append(p)
    v1.W = W
    out = {}
    for r in nine():
        sid = r["sheet"]
        im = np.asarray(Image.open(W / "pictures" / f"{sid}.jpg").convert("L"), float)
        d = np.clip(np.median(im) - im, 0, None)
        half = {"W": "W", "E": "E"}.get(r["half"])
        v1.HALF[sid] = half
        g = v1.find(W / "pictures" / f"{sid}.jpg", half)
        f = None
        if g:
            f = {c: [float(v) for v in v2.refine(d, g[c], ex[c], 20, 30)[0]] for c in vt.CORNERS}
            f = fs.snap_all(d, f) if v3.shape_ok(f) else None
        out[sid] = dict(name=r["name"], frame=f)
        print(r["name"], "answered" if f else "no answer", flush=True)
    R.mkdir(exist_ok=True)
    (R / "found.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print("exemplar sheets:", sum(1 for s, r in C.items() if len(r.get("frame", {})) == 4))


def _links():
    (R / "pictures").mkdir(parents=True, exist_ok=True)
    for r in nine():
        l = R / "pictures" / f"{r['sheet']}.jpg"
        if not l.exists():
            l.symlink_to(W / "pictures" / f"{r['sheet']}.jpg")


def eye():
    _links()
    F = json.loads((R / "found.json").read_text())
    (R / "found-snapped.json").write_text(json.dumps(F, indent=1, ensure_ascii=False))   # find() already snapped
    og.O = R
    og.serve()


def click():
    """Sheets v3 did not answer or Tuệ marked n."""
    _links()
    F = json.loads((R / "found.json").read_text())
    A = json.loads((R / "eye.json").read_text())["answers"] if (R / "eye.json").exists() else {}
    rows = [dict(sheet=s, name=v["name"], **({"extra": True} if v["name"] in STEPPED else {})) for s, v in F.items() if not v["frame"] or A.get(s) == "n"]
    (R / "click").mkdir(parents=True, exist_ok=True)
    (R / "click/draw.json").write_text(json.dumps(dict(sheets=rows), indent=1, ensure_ascii=False))
    vt.T, vt.PICS = R / "click", R / "pictures"
    vt.serve()


def place():
    """GCP = frame corner -> signed printed km (rest12/labels.json). Checks as the odd frames, overlap with all placed."""
    import place_grid_325 as pg
    import join2_325 as j2
    lab = json.loads((R / "labels.json").read_text())
    F = json.loads((R / "frames.json").read_text())
    P = j2.placements()
    for r in json.loads((ROOT / "offgrid-325/odd7/place.json").read_text()):
        P.setdefault(r["id"], dict(name=r["name"], rect=tuple(r["rect_km"])))
    rows = []
    for sid, v in F.items():
        name, f = v["name"], v["frame"]
        L = lab[name]
        if "held" in L:
            rows.append(dict(id=sid, name=name, held=[L["held"]])); continue
        C = vt.CORNERS
        X = np.array([[*f[c], 1] for c in C], float); Y = np.array([L[c] for c in C], float)
        M = np.linalg.lstsq(X, Y, rcond=None)[0]
        resid = float(np.abs(X @ M - Y).max() * 1000)
        tl, tr, br, bl = (np.array(f[c]) for c in C)
        pr = ((np.linalg.norm(tr - tl) + np.linalg.norm(br - bl)) / 2) / ((np.linalg.norm(bl - tl) + np.linalg.norm(br - tr)) / 2)
        ktl, ktr, kbr, kbl = (np.array(L[c]) for c in C)
        kr = ((np.linalg.norm(ktr - ktl) + np.linalg.norm(kbr - kbl)) / 2) / ((np.linalg.norm(kbl - ktl) + np.linalg.norm(kbr - ktr)) / 2)
        xs, ys = Y[:, 0], Y[:, 1]
        rect = (xs.min(), xs.max(), ys.min(), ys.max())
        overl = []
        for oid, o in P.items():
            rr = o["rect"]
            ax = max(0, min(rect[1], rr[1]) - max(rect[0], rr[0])); ay = max(0, min(rect[3], rr[3]) - max(rect[2], rr[2]))
            if ax * ay > 1:
                overl.append((o["name"], round(ax, 1), round(ay, 1)))
        held = []
        if abs(kr / pr - 1) > 0.02:
            held.append(f"1 size: printed {kr:.3f} vs frame {pr:.3f}")
        if resid > 150:
            held.append(f"2 residual {resid:.0f} m")
        if overl:
            held.append("3 overlap")
        extra = {c: [round(float(v), 2) for v in np.array([*f[c], 1]) @ M] for c in f if c.startswith("extra")}
        rows.append(dict(id=sid, name=name, rect_km=[float(v) for v in rect], ratio_printed=round(float(kr), 3), ratio_frame=round(float(pr), 3),
                         resid_m=round(resid), held=held, overlaps=overl, extra_corners_km=extra,
                         gcps=[dict(px=[2 * f[c][0], 2 * f[c][1]], km=L[c], lonlat=list(pg.ll(*L[c]))) for c in C]))
    (R / "place.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False))
    for r in rows:
        print(r["name"], r.get("ratio_printed"), r.get("ratio_frame"), r.get("resid_m"), r["held"], r.get("overlaps"), r.get("extra_corners_km") or "")


if __name__ == "__main__":
    {"find": find, "eye": eye, "click": click, "place": place}[sys.argv[1]]()
