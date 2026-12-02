"""Probe: PP-OCRv5 mobile det + rec load and run on one crop. Run in .venv-local-vlm."""
import sys, time
from PIL import Image
t0 = time.time()
from paddleocr import TextDetection, TextRecognition
print("import s", round(time.time() - t0, 1))
t0 = time.time()
det = TextDetection(model_name="PP-OCRv5_mobile_det")
rec = TextRecognition(model_name="PP-OCRv5_mobile_rec")
print("load s", round(time.time() - t0, 1))
p = sys.argv[1]
im = Image.open(p).convert("RGB")
print("size", im.size)
t0 = time.time()
out = det.predict(p)
print("det s", round(time.time() - t0, 2))
for r in out:
    print({k: (v if not hasattr(v, 'shape') else v.shape) for k, v in (r.items() if hasattr(r, 'items') else [])}.keys())
    polys = r.get("dt_polys") if hasattr(r, "get") else None
    print("boxes", None if polys is None else len(polys))
    print(str(r)[:600])
t0 = time.time()
rr = rec.predict(p)
print("rec s", round(time.time() - t0, 2))
print(str(rr)[:500])
