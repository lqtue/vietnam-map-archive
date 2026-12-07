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


if __name__ == "__main__":
    {"find": find, "eye": eye, "click": click}[sys.argv[1]]()
