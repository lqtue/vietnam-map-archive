#!/usr/bin/env python3
"""Step (b): cut the 200 corner crops + 10 controls (rule: docs/research/l7014-gates.md), then read them blind.

    python3 -I scripts/l7014_gates/read_corners.py crops    # cut crops -> work/l7014-gates/crops/<opaque id>.png + crops-key.json (no API)
    python3 scripts/l7014_gates/read_corners.py read        # one API call per crop (needs ANTHROPIC_API_KEY + `pip install anthropic`)

The reader gets ONLY the crop image and PROMPT below: no sheet name, corner name, expected value, country, or file name beyond an
opaque id. No tools, no files. One call per crop; a retry only on an HTTP error, same crop, same prompt. No temperature/top_p/top_k.
Model: claude-sonnet-5-5 ($2 / $10 per MTok in/out, cache price table 3 Nov 2026).
"""
import hashlib, json, random, sys, time
from pathlib import Path
import numpy as np

W = Path("work/l7014-gates"); CROPS = W / "crops"; MODEL = "claude-sonnet-5-5"; PRICE_IN, PRICE_OUT = 2.0, 10.0
K = ("NW", "NE", "SE", "SW"); SIZE = 800

PROMPT = """This image is an 800 x 800 pixel crop from a printed map sheet. Near a corner of the map frame, a map sheet prints two coordinate labels in degrees and minutes (and sometimes seconds):
- "across": the label printed above or below the frame (outside it), which names a vertical line;
- "side": the label printed to the left or right of the frame (outside it), which names a horizontal line.
Read each label exactly as printed. Give degrees, minutes and (if printed) seconds as numbers, for example 105 degrees 15 minutes 0 seconds. If a label is there but you cannot read it, answer "unreadable" for it. If no such frame-corner label is in the crop, answer "none" for it. Do not guess and do not use any knowledge about where the map is.
Answer with JSON only, in this form:
{"across": {"deg": 105, "min": 15, "sec": 0} or "unreadable" or "none", "side": {"deg": 21, "min": 30, "sec": 0} or "unreadable" or "none"}"""


def cut():
    from osgeo import gdal
    from PIL import Image
    gdal.UseExceptions()
    final = json.loads((W / "final.json").read_text())["final"]; T = json.loads((W / "truth.json").read_text())
    CROPS.mkdir(exist_ok=True)
    rng = random.Random(20261213); items = []
    for s in final:
        for k in K:
            x, y = T[s]["neatline_px"][k]
            items.append({"sheet": s, "corner": k, "kind": "corner", "cx": x + rng.randint(-150, 150), "cy": y + rng.randint(-150, 150)})
    rc = random.Random(20261214)
    for s in rc.sample(final, 10):
        P = T[s]["neatline_px"]; x0 = min(p[0] for p in P.values()) + 600 + SIZE / 2; x1 = max(p[0] for p in P.values()) - 600 - SIZE / 2
        y0 = min(p[1] for p in P.values()) + 600 + SIZE / 2; y1 = max(p[1] for p in P.values()) - 600 - SIZE / 2
        items.append({"sheet": s, "corner": None, "kind": "control", "cx": rc.uniform(x0, x1), "cy": rc.uniform(y0, y1)})
    key = {}
    for i, it in enumerate(items):
        oid = hashlib.sha256(f"{it['sheet']}{it['corner']}{it['kind']}20261215".encode()).hexdigest()[:10]
        ds = gdal.Open(str(W / "pdf" / f"{it['sheet']}.pdf"))
        x0 = int(round(it["cx"] - SIZE / 2)); y0 = int(round(it["cy"] - SIZE / 2))
        a = np.full((3, SIZE, SIZE), 255, dtype="uint8")
        sx, sy = max(x0, 0), max(y0, 0); ex, ey = min(x0 + SIZE, ds.RasterXSize), min(y0 + SIZE, ds.RasterYSize)
        a[:, sy - y0:ey - y0, sx - x0:ex - x0] = ds.ReadAsArray(sx, sy, ex - sx, ey - sy)[:3]
        Image.fromarray(np.moveaxis(a, 0, -1)).save(CROPS / f"{oid}.png")
        key[oid] = {k: it[k] for k in ("sheet", "corner", "kind")} | {"x0": x0, "y0": y0}
    (W / "crops-key.json").write_text(json.dumps(key, indent=1)); print(len(key), "crops")


def read():
    import anthropic, base64
    client = anthropic.Anthropic()   # key from the environment; never printed
    key = json.loads((W / "crops-key.json").read_text()); f = W / "reads.json"
    out = json.loads(f.read_text()) if f.exists() else {}
    for oid in key:
        if oid in out: continue
        img = base64.standard_b64encode((CROPS / f"{oid}.png").read_bytes()).decode()
        for attempt in range(3):
            try:
                r = client.messages.create(model=MODEL, max_tokens=300, messages=[{"role": "user", "content": [
                    {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": img}},
                    {"type": "text", "text": PROMPT}]}])
                break
            except (anthropic.APIConnectionError, anthropic.InternalServerError, anthropic.RateLimitError):
                time.sleep(5)
        else:
            out[oid] = {"error": "http"}; continue
        out[oid] = {"text": "".join(b.text for b in r.content if b.type == "text"), "stop": r.stop_reason,
                    "in": r.usage.input_tokens, "out": r.usage.output_tokens}
        f.write_text(json.dumps(out, indent=1))
    ti = sum(v.get("in", 0) for v in out.values()); to = sum(v.get("out", 0) for v in out.values())
    print(f"tokens in {ti} out {to} cost ${ti / 1e6 * PRICE_IN + to / 1e6 * PRICE_OUT:.3f}")


if __name__ == "__main__":
    {"crops": cut, "read": read}[sys.argv[1]]()
