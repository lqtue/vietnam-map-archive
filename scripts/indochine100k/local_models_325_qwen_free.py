"""Test 2 fallback: Qwen3-VL-4B-Instruct 4-bit free read (greedy, mlx-vlm generate), prompt as spec, strict parser.
Teacher-forced log-probs were tried first and took ~100 s per crop on the 8 GB M1, too slow for the 45-minute limit.
Runs over the 217 series-325 crops, and the 100 calibration crops (series 561, first 100 by i) for the false-accept check.
Writes local-models-325/qwen-free-325.json and qwen-free-calib.json (raw text + parsed value + seconds).
Run in work/ocr/.venv-local-vlm."""
import json
import sys
import time

from PIL import Image
from mlx_vlm import load, generate
from mlx_vlm.prompt_utils import apply_chat_template

sys.path.insert(0, "/Users/airm1/Work/Projects/vma-indochine/scripts/indochine100k")
import local_models_325 as L  # noqa: E402

REPO = "mlx-community/Qwen3-VL-4B-Instruct-4bit"
PROMPT = "What grade label is printed next to the tick? Answer like 114G,80."
GATE1 = L.WT / "tick-labels-blind300-adjudicated.json"
G1CROPS = L.MAIN / "tick-harvest-all/crops"


def ask(model, processor, path):
    img = Image.open(path).convert("RGB")
    text = apply_chat_template(processor, model.config, PROMPT, num_images=1)
    t0 = time.time()
    res = generate(model, processor, text, image=[path], max_tokens=12, temperature=0.0, verbose=False)
    txt = res.text if hasattr(res, "text") else str(res)
    return txt.strip(), round(time.time() - t0, 2)


def main(which):
    model, processor = load(REPO)
    if which == "calib":
        rows = sorted([o for o in json.loads(GATE1.read_text()) if o["status"] in ("label", "none")], key=lambda o: o["i"])[:100]
        items = [{"crop": o["crop"], "path": str(G1CROPS / o["crop"]), "label": o["label"], "target": round(float(o["target"]), 1), "axis": o["axis"]} for o in rows]
        outp = L.OUT / "qwen-free-calib.json"
    else:
        items = [{"crop": r["crop"], "path": r["path"], "label": r["label"], "target": r["target"], "axis": r["axis"]} for r in L.universe(L.crop_set())]
        outp = L.OUT / "qwen-free-325.json"
    out = {}
    for k, it in enumerate(items):
        txt, secs = ask(model, processor, it["path"])
        out[it["crop"]] = {"text": txt, "parsed": L.parse_grade(txt), "secs": secs, "label": it["label"], "target": it["target"], "axis": it["axis"]}
        if k % 20 == 0:
            print(which, k, "crops", txt, secs, flush=True)
    outp.write_text(json.dumps(out, indent=0, ensure_ascii=False))
    print("done", which, len(out), "mean s", round(sum(v["secs"] for v in out.values()) / len(out), 2), flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
