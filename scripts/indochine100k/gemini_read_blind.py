"""Gemini, zero shot, as one more reader on a blind label set. Paid API: say the cost before a run.

work/ocr/.venv/bin/python gemini_read_blind.py <label json name> <tick-harvest-all dir> <reads out.json> [limit]
  (from the main checkout; needs GEMINI_API_KEY in work/ocr/.env)

GEMINI_MODEL=gemini-3.5-flash-lite or gemini-3.8-flash picks another model (thinking level "low", the lowest
3.8 Flash accepts). Default gemini-3.1-flash-lite: the cheapest open to this key on 2026-12-01 at $0.25 per 1M input, $1.50 output
(2.5-flash-lite, $0.10/$0.40, answers 404 "no longer available to new users").
The prompt is the one the 100k audit used in production (indochine100k_georef.read_tick), unchanged. The crop
is sent without the production x2 upscale, so this is close to, not exactly, the reader the pipeline had. Only the crop image is sent: no label, target, sheet or reader output.
The crop is sent as it is, with no upscaling. Writes a Tesseract-shaped cache, {"full": v|None, "whole": v|None,
"raw": text}, which false_accept.py scores with its default gate. Responses are also cached by image hash
in <reads dir>/gemini_cache; token use is logged in <reads dir>/gemini-calls.jsonl.
"""
import json
import re
import sys
from pathlib import Path

from PIL import Image

import os
PRICES = {"gemini-3.1-flash-lite": (0.25, 1.50), "gemini-3.5-flash-lite": (0.30, 2.50), "gemini-3.8-flash": (0.75, 3.75)}
MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.1-flash-lite")  # USD per 1M tokens below; output includes thinking
PRICE_IN, PRICE_OUT = PRICES[MODEL]
THINK = MODEL == "gemini-3.1-flash-lite"  # 3.1 Flash-Lite does not think by default; the others are asked for "low"
ROOT = Path(__file__).resolve().parents[2] / "work/indochine-100k"
SYSTEM = "Read only the printed grade coordinate beside the graticule tick in this crop."
USER = ("Read the {axis} grade value printed next to the short black tick. "
        "It may appear as 112g00 or 11g90, where g is a superscript and the "
        "digits after it are decimal grade digits. Return the entire value "
        "without inference; return an empty string if absent or unclear.")
SCHEMA = {"type": "object", "properties": {"value": {"type": "string"}}, "required": ["value"]}


def parse(text, strict=False):
    """{'full': v, 'whole': v} from a reply such as 24G10', 113g90, 21G or ''.
    strict (gate 2, GEMINI_STRICT=1): a reply with more than two minute digits (17g690) is no read. Gate 1 was
    scored without it, so its 17g690 counted as 17.69, within tolerance of 17.7."""
    t = (text or "").strip()
    if strict and re.search(r"(?:[gGᵍ°º]|\^g)\s*[,.;]?\s*\d{3,}", t):
        return {"full": None, "whole": None}
    m = re.search(r"(\d{1,3})\s*(?:[gGᵍ°º]|\^g)\s*[,.;]?\s*(\d{1,2})", t)
    if m:
        mm = m[2] if len(m[2]) == 2 else m[2] + "0"
        return {"full": round(int(m[1]) + int(mm) / 100, 2), "whole": None}
    m = re.fullmatch(r"(\d{1,3})\s*(?:[gGᵍ°º]|\^g)\s*[,.]?\s*['`’]?", t)
    if m:
        return {"full": None, "whole": float(m[1])}
    return {"full": None, "whole": None}


def main():
    sys.path.insert(0, str(Path.cwd() / "work/ocr/scripts"))
    from dotenv import load_dotenv
    load_dotenv("work/ocr/.env")
    import gemini_client as G
    lab = json.loads((ROOT / sys.argv[1]).read_text())
    crops, out = Path(sys.argv[2]) / "crops", Path(sys.argv[3])
    limit = int(sys.argv[4]) if len(sys.argv) > 4 else len(lab)
    reads = json.loads(out.read_text()) if out.exists() else {}
    log = out.parent / ("gemini-calls.jsonl" if MODEL == "gemini-3.1-flash-lite" else f"calls-{MODEL}.jsonl")
    for o in lab[:limit]:
        if o["crop"] in reads:
            continue
        reply = G.extract_labels(Image.open(crops / o["crop"]).convert("RGB"), system_prompt=SYSTEM,
                                 user_prompt=USER.format(axis=o["axis"]), schema=SCHEMA, model=MODEL, thinking=THINK,
                                 log_path=log, cache_dir=out.parent / "gemini_cache")
        reads[o["crop"]] = {**parse(reply.get("value"), strict=bool(os.environ.get("GEMINI_STRICT"))),
                            "raw": reply.get("value")}
        out.write_text(json.dumps(reads))
    calls = [json.loads(l) for l in log.read_text().splitlines()] if log.exists() else []
    ti = sum(c["input_tokens"] or 0 for c in calls)
    to = sum((c["total_tokens"] or 0) - (c["input_tokens"] or 0) for c in calls)
    print(f"{len(reads)} crops read; {len(calls)} paid calls, {ti} input + {to} output tokens, "
          f"about ${ti * PRICE_IN / 1e6 + to * PRICE_OUT / 1e6:.4f}; thinking tokens "
          f"{sum(c.get('thoughts_tokens') or 0 for c in calls)}")


if __name__ == "__main__":
    main()
