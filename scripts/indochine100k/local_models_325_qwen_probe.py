"""Probe: Qwen3-VL-4B-Instruct 4-bit under mlx-vlm. Load, one prompt, teacher-forced log-prob, timing. Run in .venv-local-vlm."""
import sys, time
import mlx.core as mx
import numpy as np
from PIL import Image
from mlx_vlm import load
from mlx_vlm.prompt_utils import apply_chat_template
from mlx_vlm.utils import prepare_inputs

REPO = "mlx-community/Qwen3-VL-4B-Instruct-4bit"
PROMPT = "What grade label is printed next to the tick? Answer like 114G,80."
t0 = time.time()
model, processor = load(REPO)
print("load s", round(time.time() - t0, 1), flush=True)
tok = processor.tokenizer if hasattr(processor, "tokenizer") else processor
img = Image.open(sys.argv[1]).convert("RGB")
print("crop", img.size)
text = apply_chat_template(processor, model.config, PROMPT, num_images=1)
print("prompt repr:", repr(text)[:300])
inp = prepare_inputs(processor, images=[img], prompts=[text])
print("keys", list(inp.keys()))
ids = inp["input_ids"]
print("ids shape", ids.shape)
ans = tok.encode("114G,80", add_special_tokens=False)
full = tok.encode(text + "114G,80", add_special_tokens=False)
print("ans toks", ans, "full tail ok", full[-len(ans):] == ans, "n prompt", ids.shape[-1])
t0 = time.time()
kw = {k: v for k, v in inp.items() if k not in ("input_ids", "attention_mask")}
x = mx.concatenate([ids, mx.array([ans])], axis=1) if ids.ndim == 2 else None
logits = model(x, pixel_values=inp.get("pixel_values"), mask=inp.get("attention_mask"), **{k: v for k, v in kw.items() if k != "pixel_values"})
mx.eval(logits)
print("fwd s", round(time.time() - t0, 2), "logits", logits.shape)
