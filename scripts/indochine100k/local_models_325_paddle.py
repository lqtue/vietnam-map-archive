"""Test 1, stage A: PP-OCRv5 mobile det + rec on every series-325 crop (run in work/ocr/.venv-local-vlm).
Writes local-models-325/paddle-det-rec.json (per crop: boxes, scores, rec text per box, rec text on the full crop,
seconds) and the padded box images for v3 (local-models-325/boxes/<crop>_<k>.png). Padding 4 px, clamped."""
import json
import sys
import time
from pathlib import Path

from PIL import Image
from paddleocr import TextDetection, TextRecognition

sys.path.insert(0, "/Users/airm1/Work/Projects/vma-indochine/scripts/indochine100k")
import local_models_325 as L  # noqa: E402

PAD = 4
BOX = L.OUT / "boxes"
BOX.mkdir(parents=True, exist_ok=True)
rows = L.universe(L.crop_set())
det = TextDetection(model_name="PP-OCRv5_mobile_det")
rec = TextRecognition(model_name="PP-OCRv5_mobile_rec")
res = {}
for r in rows:
    t0 = time.time()
    im = Image.open(r["path"]).convert("RGB")
    W, H = im.size
    d = det.predict(r["path"])[0]
    polys = [p.tolist() for p in d["dt_polys"]]
    scores = [float(s) for s in d["dt_scores"]]
    boxes, texts = [], []
    for k, poly in enumerate(polys):
        xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
        x0, x1 = max(0, min(xs) - PAD), min(W, max(xs) + PAD)
        y0, y1 = max(0, min(ys) - PAD), min(H, max(ys) + PAD)
        if x1 - x0 < 2 or y1 - y0 < 2:
            continue
        fn = BOX / f"{r['crop'][:-4]}_{k}.png"
        im.crop((x0, y0, x1, y1)).save(fn)
        boxes.append({"k": k, "file": str(fn), "xyxy": [x0, y0, x1, y1], "det_score": scores[k]})
        texts.append(rec.predict(str(fn))[0]["rec_text"])
    for b, t in zip(boxes, texts):
        b["rec_text"] = t
    full = rec.predict(r["path"])[0]
    res[r["crop"]] = {"set": r["set"], "axis": r["axis"], "target": r["target"], "label": r["label"], "W": W, "H": H,
                      "boxes": boxes, "rec_full_text": full["rec_text"], "secs": round(time.time() - t0, 3)}
    if len(res) % 50 == 0:
        print(len(res), "crops", flush=True)
(L.OUT / "paddle-det-rec.json").write_text(json.dumps(res, indent=0, ensure_ascii=False))
n_box = sum(len(v["boxes"]) for v in res.values())
secs = sum(v["secs"] for v in res.values())
print("crops", len(res), "boxes", n_box, "mean s/crop", round(secs / len(res), 3))
