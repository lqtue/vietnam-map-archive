"""The OCR worker (PACKAGE.md step 3). Standalone: the same file runs on this Mac (cpu) and on a Colab GPU.

    python ocr_worker.py <settings.json> <images dir> <out.json> <cpu|gpu>

Reads every image in the folder with the frozen settings and writes {file: [texts]}. Resumes from <out.json>."""
import json, os, sys, time
import numpy as np
from PIL import Image, ImageOps, ImageFilter


def main(settings, images, out, device):
    S = json.load(open(settings))
    from paddleocr import PaddleOCR
    kw = dict(text_detection_model_name=S["det"], text_recognition_model_name=S["rec"],
              use_doc_orientation_classify=False, use_doc_unwarping=False, use_textline_orientation=False)
    if device == "gpu": kw["device"] = "gpu:0"
    ocr = PaddleOCR(**kw)
    texts = json.load(open(out)) if os.path.exists(out) else {}
    files = sorted(f for f in os.listdir(images) if f.lower().endswith((".jpg", ".png")) and f not in texts)
    t0 = time.time()
    for i, f in enumerate(files):
        im = Image.open(os.path.join(images, f)).convert("RGB")
        im = im.resize((im.width * S["upscale"], im.height * S["upscale"]), Image.LANCZOS)
        if S.get("autocontrast_sharpen"):
            im = ImageOps.autocontrast(im.convert("L")).filter(ImageFilter.SHARPEN).convert("RGB")
        if S.get("boxes"):                     # whole-page reads (margins): lines with their boxes and scores, one rotation
            r = ocr.predict(np.asarray(im))[0]
            texts[f] = {"lines": [str(t) for t in r["rec_texts"]], "boxes": [[int(v) for v in b] for b in r["rec_boxes"]],
                        "scores": [round(float(x), 3) for x in r["rec_scores"]], "width": im.width, "height": im.height}
            continue
        T = []
        for rot in S["rotations"]:
            T += [str(t) for t in ocr.predict(np.asarray(im.rotate(rot, expand=True)))[0]["rec_texts"]]
        texts[f] = T
        if i % 20 == 0:
            json.dump(texts, open(out, "w"), ensure_ascii=False); print(i, len(files), round(time.time() - t0), flush=True)
    json.dump(texts, open(out, "w"), ensure_ascii=False); print("DONE", len(texts), round(time.time() - t0), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:5])
