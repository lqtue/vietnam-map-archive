"""Tight second read (reader v13, docs/research/km-reader-local-325.md). Standalone, runs on Colab (gpu) or here (cpu).
    python ocr_tight_worker.py <settings.json> <images dir> <out.json> <cpu|gpu>
Writes {file: [[bare number, tight texts...] per box]} for every bare-number box of the frozen first read. Resumes from <out.json>."""
import json, os, re, sys, time
import numpy as np
from PIL import Image, ImageOps, ImageFilter
BARE = re.compile(r"^\.?\d{1,3}([.,]5)?$")

def main(settings, images, out, device):
    S = json.load(open(settings))
    from paddleocr import PaddleOCR
    kw = dict(text_detection_model_name=S["det"], text_recognition_model_name=S["rec"],
              use_doc_orientation_classify=False, use_doc_unwarping=False, use_textline_orientation=False)
    if device == "gpu": kw["device"] = "gpu:0"
    ocr = PaddleOCR(**kw)
    res = json.load(open(out)) if os.path.exists(out) else {}
    files = sorted(f for f in os.listdir(images) if f.lower().endswith((".jpg", ".png")) and f not in res)
    t0 = time.time()
    for i, f in enumerate(files):
        im = Image.open(os.path.join(images, f)).convert("RGB")
        im = im.resize((im.width * S["upscale"], im.height * S["upscale"]), Image.LANCZOS)
        if S.get("autocontrast_sharpen"):
            im = ImageOps.autocontrast(im.convert("L")).filter(ImageFilter.SHARPEN).convert("RGB")
        T = []
        for rot in S["rotations"]:
            r = im.rotate(rot, expand=True); p = ocr.predict(np.asarray(r))[0]
            boxes = p.get("rec_boxes"); texts = p["rec_texts"]
            if boxes is None: continue
            for t, b in zip(texts, np.asarray(boxes).tolist()):
                if not BARE.match(str(t).replace(" ", "")): continue
                x1, y1, x2, y2 = b; h = max(1.0, y2 - y1)
                c = r.crop((max(0, x1 - .3 * h), max(0, y1 - 1.0 * h), min(r.width, x2 + 1.5 * h), min(r.height, y2 + .4 * h)))
                c = c.resize((c.width * 2, c.height * 2), Image.LANCZOS)
                T.append([str(t)] + [str(x) for x in ocr.predict(np.asarray(c))[0]["rec_texts"]])
        res[f] = T
        if i % 20 == 0:
            json.dump(res, open(out, "w"), ensure_ascii=False); print(i, len(files), round(time.time() - t0), flush=True)
    json.dump(res, open(out, "w"), ensure_ascii=False); print("DONE", len(res), round(time.time() - t0), flush=True)

if __name__ == "__main__":
    main(*sys.argv[1:5])
