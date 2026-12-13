"""1st-edition cell step: local corner-km reader (v10 on four corners now; rules and results in docs/research/km-reader-local-325.md).
Hypothesis = the catalogue's cell; the reader fixes it, contradicts it, or declines. Crops are cut at the corner finder's
top corners (or, where the finder declined, where its other corners put them); tiles host only; cached locally.

    VMA_TILES_R2=1 python3 -m vma_place.cell_325 fetch     # crops not yet cached
    <ocr venv>/python -m vma_place.cell_325 read          # CPU OCR (frozen settings), writes cells-325.json
    python3 -m vma_place.cell_325 gpu                    # same, from the Colab GPU texts (gpu/texts-gpu.json)"""
from __future__ import annotations
import json, os, sys
from pathlib import Path
import numpy as np

REPO = Path(__file__).resolve().parents[3]
W = REPO / "work/indochine-100k"
OUT = W / "km-cells-325"
BOX = {"NW": (-280, -180, 800, 260), "NE": (-520, -180, 800, 280)}
sys.path.insert(0, str(REPO / "scripts/indochine100k"))

def targets(corners=("NW", "NE")):
    from . import route_325 as M
    S = M.sheets(); out = {}
    for sid, s in S.items():
        f, ok = M.place(s)
        if f is None: continue
        rec = s["record_nw"]
        if rec is None: continue
        pts = {c: np.array(v, float) for c, v in ok.items()}
        A = np.array([[*pts[c], 1] for c in sorted(pts)]); B = np.array([s["rect"][c] for c in sorted(pts)])
        if len(pts) >= 3: Minv = np.linalg.lstsq(np.c_[B, np.ones(len(B))], A[:, :2], rcond=None)[0]
        else:
            Minv = None
        crops = {}
        for c in corners:
            if c in pts: px = pts[c]
            elif Minv is not None: px = np.array([*s["rect"][c], 1]) @ Minv
            else:
                # 2 corners: move by the known frame size along the fitted axes
                a, b = sorted(pts); pa, pb = pts[a], pts[b]; ga, gb = np.array(s["rect"][a]), np.array(s["rect"][b])
                ex = (pb - pa) / np.linalg.norm(gb - ga)                     # px per metre along a-b
                rot = np.array([[0, 1], [-1, 0]]) if True else None
                gv = np.array(s["rect"][c]) - ga; u = (gb - ga) / np.linalg.norm(gb - ga); v = np.array([-u[1], u[0]])
                pu = ex; pv = np.array([pu[1], -pu[0]])                      # pixel y points down
                px = pa + (gv @ u) * pu + (gv @ v) * pv
            crops[c] = [float(px[0]), float(px[1])]
        x0, y1 = rec
        hkm = round((s["record"][1] if s["record"] else 50000) / 1000 / 50) * 50 or 50      # sheet height, 50 km
        ex = {"NW": [x0, y1], "NE": [x0 + s["record_wkm"], y1], "SW": [x0, y1 - hkm], "SE": [x0 + s["record_wkm"], y1 - hkm]}
        out[sid] = dict(name=s["name"], crops=crops, expect={c: ex[c] for c in corners})
    return out

def fetch():
    assert os.environ.get("VMA_TILES_R2") == "1", "set VMA_TILES_R2=1"
    import requests
    sys.path.insert(0, str(REPO / "work/core"))
    from vma_core import iiif as I
    real, n = I._vma_get, [0]
    def only(url, *a, **k):
        assert url.startswith("https://tiles.maparchive.vn/"), f"refused: {url}"; n[0] += 1; return real(url, *a, **k)
    I._vma_get = only
    L = json.loads((W / "first-325/live-after-write-2026-12-07.json").read_text()); base = {s["id"]: s["iiif_image"] for s in L["first"]}
    (OUT / "crops").mkdir(parents=True, exist_ok=True); (OUT / ".gitignore").write_text("*\n")
    T = targets(); (OUT / "targets.json").write_text(json.dumps(T, indent=1, ensure_ascii=False))
    for sid, t in T.items():
        info = None
        for c, (x, y) in t["crops"].items():
            out = OUT / "crops" / f"{sid}.{c}.jpg"
            if out.exists(): continue
            info = info or I.get_image_info(base[sid]); Wd, H = info["width"], info["height"]
            dx, dy, w, h = BOX[c]; X0, Y0 = max(0, int(x + dx)), max(0, int(y + dy)); X1, Y1 = min(Wd, int(x + dx + w)), min(H, int(y + dy + h))
            I.fetch_crop_level0(base[sid], X0, Y0, X1 - X0, Y1 - Y0, (X1 - X0) // 2).convert("RGB").save(out, quality=92)
    print("sheets", len(T), "| tile requests", n[0])

def read():
    """CPU OCR of any crops without text, then decide."""
    from PIL import Image, ImageOps, ImageFilter
    from paddleocr import PaddleOCR
    T = json.loads((OUT / "targets.json").read_text()); cache = OUT / "ocr.json"
    texts = json.loads(cache.read_text()) if cache.exists() else {}
    ocr = PaddleOCR(text_detection_model_name="PP-OCRv5_server_det", text_recognition_model_name="PP-OCRv5_server_rec",
                    use_doc_orientation_classify=False, use_doc_unwarping=False, use_textline_orientation=False)
    for sid in T:
        for c in ("NW", "NE"):
            f = f"{sid}.{c}.jpg"
            if f in texts or not (OUT / "crops" / f).exists(): continue
            im = Image.open(OUT / "crops" / f).convert("RGB"); im = im.resize((im.width * 3, im.height * 3), Image.LANCZOS)
            im = ImageOps.autocontrast(im.convert("L")).filter(ImageFilter.SHARPEN).convert("RGB")
            R = []
            for rot in (0, 90, 270): R += [str(t) for t in ocr.predict(np.asarray(im.rotate(rot, expand=True)))[0]["rec_texts"]]
            texts[f] = R; cache.write_text(json.dumps(texts, ensure_ascii=False))
    decide(T, texts, "cpu")

def gpu():
    """Decide from the Colab GPU texts (same frozen OCR settings, device gpu:0); no OCR here."""
    T = json.loads((OUT / "bottom" / "targets4.json").read_text())        # all four corners (top + bottom)
    texts = {k[2:]: v for k, v in json.loads((OUT / "gpu" / "texts-gpu.json").read_text()).items() if k.startswith("c_")}
    texts.update({k[2:]: v for k, v in json.loads((OUT / "bottom" / "texts-gpu.json").read_text()).items() if k.startswith("c_")})
    decide(T, texts, "gpu")

def decide(T, texts, source):
    import km_reader11_325 as V      # reader v11 (13 Dec): v10 on all four corners + the sibling half supplies the up value; 0 of all plants (incl. W/E swaps), 157 of 196 fixed; development
    cs = {sid: {c: (texts[f"{sid}.{c}.jpg"], t["expect"][c]) for c in ("NW", "NE", "SW", "SE") if f"{sid}.{c}.jpg" in texts} for sid, t in T.items()}
    by = {}
    for sid, t in T.items(): by.setdefault(V.base(t["name"]), {})[V.half(t["name"])] = sid
    cells = {}
    for sid, t in T.items():
        o = {"W": "E", "E": "W"}.get(V.half(t["name"])); sb = by.get(V.base(t["name"]), {}).get(o) if o else None
        cells[t["name"]] = dict(sheet=sid, verdict=V.sheet(cs[sid], cs.get(sb)) if cs[sid] else "decline", expect=t["expect"], reader="v11-4c-sibling", texts=source)
    (W / "cells-325.json").write_text(json.dumps(cells, indent=1, ensure_ascii=False))
    from collections import Counter
    print(Counter(v["verdict"] for v in cells.values()))

if __name__ == "__main__":
    {"fetch": fetch, "read": read, "gpu": gpu}[sys.argv[1]]()
