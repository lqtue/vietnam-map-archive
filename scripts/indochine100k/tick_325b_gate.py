"""Series-325 gate B: the frozen reader (PP-OCRv5 mobile detector + v3) and its one scoring. See tick-blind-gate-325b.md.

Run from the main checkout's work/indochine-100k, in three steps:
  1. ../ocr/.venv-local-vlm/bin/python <this> det     PP-OCRv5_mobile_det on every crop; padded boxes -> tick-325b/boxes/
  2. ../ocr/.venv-train/bin/python <this> read        v3 on the full crop and on every box -> tick-325b/reads.json
     (PYTHONPATH=<worktree>/scripts/indochine100k)
  3. python3 <this> score                              once, after the label check is committed -> tick-325b/score.json

Accept rule (frozen): a value v on the crop's axis is accepted when |v - expected tick| <= 1.0 grade (window rule) and
accept_v2(read_lex_v3(image), v, tau 3.0, guard -1.0, whole=False) holds on the full crop OR on any detector box.
Values tried: every value of tick_nn.lexicon(axis). Detector boxes are padded 4 px and clamped to the crop."""
import json, sys, time
from pathlib import Path

HERE = Path.cwd()
D = HERE / "tick-325b"
WT = Path(__file__).resolve().parents[2] / "work/indochine-100k"
DRAW = WT / "tick-labels-325b-blind300.json"
LABELS = WT / "tick-labels-325b-checked.json"
PAD, WIN, TAU, G = 4, 1.0, 3.0, -1.0
step = sys.argv[1]

if step == "det":
    from PIL import Image
    from paddleocr import TextDetection
    det = TextDetection(model_name="PP-OCRv5_mobile_det")
    (D / "boxes").mkdir(parents=True, exist_ok=True)
    out = {}
    for o in json.loads(DRAW.read_text()):
        p = D / "crops" / o["crop"]
        if not p.exists():
            out[o["crop"]] = None; continue
        im = Image.open(p).convert("RGB"); W, H = im.size
        files = []
        for k, poly in enumerate(det.predict(str(p))[0]["dt_polys"]):
            xs = [q[0] for q in poly]; ys = [q[1] for q in poly]
            x0, x1 = max(0, min(xs) - PAD), min(W, max(xs) + PAD)
            y0, y1 = max(0, min(ys) - PAD), min(H, max(ys) + PAD)
            if x1 - x0 < 2 or y1 - y0 < 2:
                continue
            f = D / "boxes" / f"{o['crop'][:-4]}_{k}.png"
            im.crop((int(x0), int(y0), int(x1), int(y1))).save(f); files.append(f.name)
        out[o["crop"]] = files
    (D / "boxes.json").write_text(json.dumps(out, indent=0))
    print("det", len(out), "crops,", sum(len(v or []) for v in out.values()), "boxes")

elif step == "read":
    from PIL import Image
    from tick_nn import load, lexicon
    from tick_v3 import read_lex_v3
    from tick_score_v2 import accept_v2
    net = load("tick-nn3/weights.pt")
    boxes = json.loads((D / "boxes.json").read_text())
    out = {}
    for o in json.loads(DRAW.read_text()):
        if boxes.get(o["crop"]) is None:
            out[o["crop"]] = None; continue
        t = float(o["target"]); t0 = time.time()
        vals = [v for v in sorted({round(v, 2) for v, _, _ in lexicon(o["axis"])}) if abs(v - t) <= WIN + 1e-9]
        def acc(path):
            e = read_lex_v3(Image.open(path), o["axis"], net)
            return [v for v in vals if accept_v2(e, v, TAU, G, whole=False)]
        full = acc(D / "crops" / o["crop"])
        per_box = [acc(D / "boxes" / f) for f in boxes[o["crop"]]]
        out[o["crop"]] = {"full": full, "boxes": per_box, "accepted": sorted(set(full) | {v for b in per_box for v in b}),
                          "secs": round(time.time() - t0, 2)}
    (D / "reads.json").write_text(json.dumps(out, indent=0))
    print("read", len(out))

elif step == "score":
    from scipy.stats import beta
    reads = json.loads((D / "reads.json").read_text())
    n = lab = cor = 0; fas = []
    for o in json.loads(LABELS.read_text()):
        if o["status"] not in ("label", "none") or reads.get(o["crop"]) is None:
            continue
        n += 1; av = [round(v, 2) for v in reads[o["crop"]]["accepted"]]
        if o["status"] == "label":
            lab += 1; l0 = round(float(o["label"]), 2)
            cor += l0 in av
            if any(abs(v - l0) > 1e-6 for v in av):
                fas.append(o["i"])
        elif av:
            fas.append(o["i"])
    k = len(fas)
    res = {"scored": n, "labelled": lab, "correct": cor, "read_share": round(cor / lab, 4) if lab else None,
           "false_accepts": k, "fa_crops": fas, "fa_upper95": float(beta.ppf(0.95, k + 1, n - k)),
           "passes_fa": float(beta.ppf(0.95, k + 1, n - k)) <= 0.02, "passes_cover": lab > 0 and cor / lab >= 0.85}
    res["passes"] = res["passes_fa"] and res["passes_cover"]
    (D / "score.json").write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))
