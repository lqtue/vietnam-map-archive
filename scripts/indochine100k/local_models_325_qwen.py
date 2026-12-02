"""Test 2 (Qwen3-VL-4B-Instruct 4-bit, mlx-vlm): teacher-forced log-probs of each candidate answer, with the crop and
with a blank grey image of the same size. Run in work/ocr/.venv-local-vlm.

  python local_models_325_qwen.py calib   # 100 gate-1 crops of series 561 (first 100 by i), raw -> qwen-calib-raw.json
  python local_models_325_qwen.py s325    # 217 series-325 crops, raw -> qwen-325-raw.json (needs qwen-mg.json first)

Candidates for expected tick t: t-0.2, t-0.1, t, t+0.1, t+0.2. Answer string for v = "NNG,MM" (MM hundredths);
a value ending in .0 also has the whole form "NNG"; the value's log-prob is logsumexp over its forms.
Per-crop record: lp_img[v], lp_blank[v] (sum over answer tokens), seconds.
"""
import json
import math
import sys
import time
from pathlib import Path

import mlx.core as mx
from PIL import Image
from mlx_vlm import load
from mlx_vlm.prompt_utils import apply_chat_template
from mlx_vlm.utils import prepare_inputs

sys.path.insert(0, "/Users/airm1/Work/Projects/vma-indochine/scripts/indochine100k")
import local_models_325 as L  # noqa: E402

REPO = "mlx-community/Qwen3-VL-4B-Instruct-4bit"
PROMPT = "What grade label is printed next to the tick? Answer like 114G,80."
WT = L.WT
GATE1 = WT / "tick-labels-blind300-adjudicated.json"
G1CROPS = L.MAIN / "tick-harvest-all/crops"


def forms(v):
    n = int(math.floor(v + 1e-9)); mm = int(round((v - n) * 100))
    if mm == 0:
        return [f"{n}G", f"{n}G,00"]
    return [f"{n}G,{mm:02d}"]


def cands(t):
    return [round(t + d, 1) for d in (-0.2, -0.1, 0.0, 0.1, 0.2)]


def sum_lp(model, tok, ids, pix, extra, ans_ids):
    x = mx.concatenate([ids, mx.array([ans_ids])], axis=1)
    out = model(x, pixel_values=pix, **extra)
    logits = out.logits[0] if hasattr(out, "logits") else out[0]
    L_ = len(ans_ids)
    lg = logits[-L_ - 1:-1]
    lp = lg - mx.logsumexp(lg, axis=-1, keepdims=True)
    tot = 0.0
    for j, t in enumerate(ans_ids):
        tot += float(lp[j, t])
    return tot


def run_crop(model, tok, processor, img, t):
    text = apply_chat_template(processor, model.config, PROMPT, num_images=1)
    out = {"img": {}, "blank": {}}
    W, H = img.size
    blank = Image.new("RGB", (W, H), (128, 128, 128))
    for tag, im in (("img", img), ("blank", blank)):
        inp = prepare_inputs(processor, images=[im], prompts=[text])
        ids = inp["input_ids"]
        pix = inp.get("pixel_values")
        extra = {k: v for k, v in inp.items() if k not in ("input_ids", "pixel_values", "attention_mask")}
        for v in cands(t):
            vals = []
            for f in forms(v):
                a = tok.encode(f, add_special_tokens=False)
                vals.append(sum_lp(model, tok, ids, pix, extra, a))
            m = max(vals)
            out[tag][str(v)] = m + math.log(sum(math.exp(x - m) for x in vals))
    return out


def main(mode):
    model, processor = load(REPO)
    tok = processor.tokenizer if hasattr(processor, "tokenizer") else processor
    if mode == "calib":
        rows = [o for o in json.loads(GATE1.read_text()) if o["status"] in ("label", "none")]
        rows = sorted(rows, key=lambda o: o["i"])[:100]
        items = [{"crop": o["crop"], "path": str(G1CROPS / o["crop"]), "target": round(float(o["target"]), 1),
                  "label": o["label"], "i": o["i"], "axis": o["axis"]} for o in rows]
        outp = L.OUT / "qwen-calib-raw.json"
    else:
        rows = L.universe(L.crop_set())
        items = [{"crop": r["crop"], "path": r["path"], "target": r["target"], "label": r["label"], "i": r["crop"], "axis": r["axis"]} for r in rows]
        outp = L.OUT / "qwen-325-raw.json"
    raw = json.loads(outp.read_text()) if outp.exists() else {}
    t0 = time.time()
    for k, it in enumerate(items):
        if it["crop"] in raw:
            continue
        t1 = time.time()
        img = Image.open(it["path"]).convert("RGB")
        r = run_crop(model, tok, processor, img, it["target"])
        r.update({"target": it["target"], "label": it["label"], "axis": it["axis"], "secs": round(time.time() - t1, 2), "size": list(img.size)})
        raw[it["crop"]] = r
        if k % 10 == 0:
            outp.write_text(json.dumps(raw))
            print(k, "crops", round(time.time() - t0), "s", flush=True)
    outp.write_text(json.dumps(raw, indent=0))
    secs = [v["secs"] for v in raw.values()]
    print("done", mode, len(raw), "mean s/crop", round(sum(secs) / len(secs), 2), flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
