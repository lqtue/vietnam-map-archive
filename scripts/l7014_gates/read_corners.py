#!/usr/bin/env python3
"""Step (b): cut the 200 corner crops + 10 controls (rule: docs/research/l7014-gates.md), then read them blind.

    python3 -I scripts/l7014_gates/read_corners.py crops    # cut crops -> work/l7014-gates/crops/<opaque id>.png + crops-key.json (no API)
    python3 scripts/l7014_gates/read_corners.py read [--provider anthropic|gemini]   # one API call per crop, default anthropic
        anthropic: needs ANTHROPIC_API_KEY + `pip install anthropic`.
        gemini (9 Dec amendment, docs/research/l7014-gates.md): GEMINI_API_KEY from the environment or GEMINI_ENV_FILE (a .env path);
        run with work/ocr/.venv/bin/python (has google-genai). 1 request per second. Never prints the key.

The reader gets ONLY the crop image and PROMPT below: no sheet name, corner name, expected value, country, or file name beyond an
opaque id. No tools, no files. One call per crop; a retry only on an HTTP error, same crop, same prompt. No temperature/top_p/top_k.
Model: claude-sonnet-5-5 ($2 / $10 per MTok in/out, cache price table 3 Nov 2026), or (amendment 9 Dec) gemini-3.8-flash
($0.75 / $3.75 per MTok in/out through 31 Dec 2026; billed output = total tokens - prompt tokens, thinking included).
"""
import hashlib, json, random, sys, time
from pathlib import Path
import numpy as np

W = Path("work/l7014-gates"); CROPS = W / "crops"; MODEL = "claude-sonnet-5-5"; PRICE_IN, PRICE_OUT = 2.0, 10.0
GEMINI_MODEL = "gemini-3.8-flash"; G_IN, G_OUT = 0.75, 3.75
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


def _gemini_client():
    import os
    from google import genai
    key = os.environ.get("GEMINI_API_KEY")
    if not key and os.environ.get("GEMINI_ENV_FILE"):
        for line in Path(os.environ["GEMINI_ENV_FILE"]).read_text().splitlines():
            if line.startswith("GEMINI_API_KEY="): key = line.split("=", 1)[1].strip().strip("\"'")
    if not key: raise SystemExit("no GEMINI_API_KEY (environment or GEMINI_ENV_FILE)")
    return genai.Client(api_key=key)   # key is never printed


def read(provider="anthropic"):
    import base64
    gem = provider == "gemini"
    if gem:
        from google.genai import types
        client = _gemini_client()
    else:
        import anthropic
        client = anthropic.Anthropic()   # key from the environment; never printed
    key = json.loads((W / "crops-key.json").read_text()); f = W / ("reads.json" if not gem else "reads.json")
    out = json.loads(f.read_text()) if f.exists() else {}
    import threading
    from concurrent.futures import ThreadPoolExecutor
    lock = threading.Lock(); gate = threading.Lock(); last = [0.0]

    def one(oid):
        with gate:   # at most one request START per second, overall (8 calls may be in flight: thinking makes a call take ~30 s)
            time.sleep(max(0, 1.0 - (time.time() - last[0]))); last[0] = time.time()
        for attempt in range(3):
            try:
                if gem:
                    r = client.models.generate_content(model=GEMINI_MODEL, contents=[
                        types.Part.from_bytes(data=(CROPS / f"{oid}.png").read_bytes(), mime_type="image/png"), PROMPT],
                        config=types.GenerateContentConfig(max_output_tokens=4000))
                else:
                    img = base64.standard_b64encode((CROPS / f"{oid}.png").read_bytes()).decode()
                    r = client.messages.create(model=MODEL, max_tokens=300, messages=[{"role": "user", "content": [
                        {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": img}},
                        {"type": "text", "text": PROMPT}]}])
                break
            except Exception as e:   # HTTP-level errors only are retried, same crop, same prompt
                if type(e).__name__ not in ("APIConnectionError", "InternalServerError", "RateLimitError", "ServerError", "ClientError", "APIError"):
                    raise
                print("http error", type(e).__name__, getattr(e, "code", ""), flush=True); time.sleep(5)
        else:
            res = {"error": "http"}
            with lock: out[oid] = res
            return
        if gem:
            u = r.usage_metadata; pin = u.prompt_token_count or 0; tot = u.total_token_count or 0
            res = {"text": r.text or "", "stop": str(r.candidates[0].finish_reason) if r.candidates else "none",
                   "in": pin, "out": tot - pin, "model": GEMINI_MODEL, "cost": pin / 1e6 * G_IN + (tot - pin) / 1e6 * G_OUT}
        else:
            res = {"text": "".join(b.text for b in r.content if b.type == "text"), "stop": r.stop_reason,
                   "in": r.usage.input_tokens, "out": r.usage.output_tokens, "model": MODEL,
                   "cost": r.usage.input_tokens / 1e6 * PRICE_IN + r.usage.output_tokens / 1e6 * PRICE_OUT}
        with lock:
            out[oid] = res; f.write_text(json.dumps(out, indent=1))

    todo = [o for o in key if not (o in out and "text" in out[o])]
    with ThreadPoolExecutor(8 if gem else 1) as ex: list(ex.map(one, todo))
    ti = sum(v.get("in", 0) for v in out.values()); to = sum(v.get("out", 0) for v in out.values())
    print(f"tokens in {ti} out {to} cost ${sum(v.get('cost', 0) for v in out.values()):.3f}")


if __name__ == "__main__":
    if sys.argv[1] == "crops": cut()
    else: read(sys.argv[sys.argv.index("--provider") + 1] if "--provider" in sys.argv else "anthropic")
