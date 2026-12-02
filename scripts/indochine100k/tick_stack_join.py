"""Exploratory: read two-line (stacked) labels by joining a detector box with the box directly under it.

Run from the main checkout's work/indochine-100k:
  1. ../ocr/.venv-local-vlm/bin/python <this> det  <set dir> <draw json>          -> <set dir>/polys.json (PP-OCRv5_mobile_det boxes, xyxy)
  2. ../ocr/.venv-train/bin/python <this> read <set dir> <draw json> [ids,...]   -> <set dir>/stack-reads.json
     (PYTHONPATH=<worktree>/scripts/indochine100k)
Join rule: box B is "under" box A when their x-ranges overlap by >= 50% of the narrower box, B starts at least 0.4 of A's
height below A's top, and the gap B.top - A.bottom is between -0.4 and 0.6 of A's height. A tall box (two lines) is also
split at its emptiest ink row in the middle third, and its halves join. The pair is pasted side by side (B scaled to A's height, a small
white gap between) and read with read_lex_v3. Each join image is read like a detector box: accepted values are the
union over the full crop, single boxes and joins. Each accepted value's best margin is saved (score_full, score_box), so
the scorer can hold box-only values to a higher bar (tick_stack_score.py, tau_box 4.0). Built on spent crops; frozen for
series-325 gate C (docs/research/tick-blind-gate-325c.md) together with tick_stack_score.py."""
import json, sys
from pathlib import Path

PAD, WIN, TAU, G = 4, 1.0, 3.0, -1.0
step, D, DRAW = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
draw = json.loads(DRAW.read_text())

if step == "det":
    from paddleocr import TextDetection
    det = TextDetection(model_name="PP-OCRv5_mobile_det")
    out = {}
    for o in draw:
        p = D / "crops" / o["crop"]
        if not p.exists():
            continue
        import numpy as np
        from PIL import Image
        im = Image.open(p).convert("RGB"); big = np.array(im.resize((im.width * 2, im.height * 2), Image.LANCZOS))
        polys = det.predict(big)[0]["dt_polys"]  # detector on a 2x crop: the label text is small
        out[o["crop"]] = [[float(min(q[0] for q in pl)) / 2, float(min(q[1] for q in pl)) / 2, float(max(q[0] for q in pl)) / 2, float(max(q[1] for q in pl)) / 2] for pl in polys]
    (D / "polys.json").write_text(json.dumps(out))
    print("det", len(out))

elif step == "read":
    from PIL import Image
    from tick_nn import load, lexicon
    from tick_v3 import read_lex_v3
    from tick_score_v2 import accept_v2, pairs
    net = load("tick-nn3/weights.pt")
    polys = json.loads((D / "polys.json").read_text())
    ids = set(int(x) for x in sys.argv[4].split(",")) if len(sys.argv) > 4 else None

    def pad(b, W, H):
        return (max(0, int(b[0] - PAD)), max(0, int(b[1] - PAD)), min(W, int(b[2] + PAD)), min(H, int(b[3] + PAD)))

    def split_tall(im, b):
        """a box holding two text lines: split at the emptiest ink row in its middle third"""
        import numpy as np
        x0, y0, x1, y1 = [int(v) for v in b]
        if y1 - y0 < 30 or (y1 - y0) < 0.6 * (x1 - x0):
            return None
        g = np.array(im.convert("L").crop((x0, y0, x1, y1)), float)
        ink = (g < 120).sum(1); h = len(ink); lo, hi = h // 3, 2 * h // 3
        r = lo + int(np.argmin(ink[lo:hi]))
        return [x0, y0, x1, y0 + r], [x0, y0 + r, x1, y1]

    def joins(im, bs):
        W, H = im.size; out = []
        for b in list(bs):
            sp = split_tall(im, b)
            if sp:
                bs = bs + list(sp)
        for a in bs:
            for b in bs:
                if a is b:
                    continue
                ov = min(a[2], b[2]) - max(a[0], b[0]); h = a[3] - a[1]
                if ov < 0.5 * min(a[2] - a[0], b[2] - b[0]) or not (-0.4 * h <= b[1] - a[3] <= 0.6 * h) or b[1] <= a[1] + 0.4 * h:
                    continue
                A = im.crop(pad(a, W, H)); Bm = im.crop(pad(b, W, H))
                Bm = Bm.resize((max(1, int(Bm.width * A.height / Bm.height)), A.height))
                j = Image.new(A.mode, (A.width + Bm.width + 6, A.height), (255, 255, 255) if A.mode == "RGB" else 255)
                j.paste(A, (0, 0)); j.paste(Bm, (A.width + 6, 0)); out.append(j)
        return out

    res = {}; bare_hits = []
    for o in draw:
        if (ids and o["i"] not in ids) or o["crop"] not in polys:
            continue
        im = Image.open(D / "crops" / o["crop"]).convert("RGB"); W, H = im.size
        t = float(o["target"])
        vals = [v for v in sorted({round(v, 2) for v, _, _ in lexicon(o["axis"])}) if abs(v - t) <= WIN + 1e-9]
        bare_ok = abs(t * 10 - round(t * 10)) < 1e-6 and round(t * 10) % 10 == 0  # expected tick is a whole grade
        def acc(img):
            e = read_lex_v3(img, o["axis"], net)
            a = [v for v in vals if accept_v2(e, v, TAU, G, whole=False)]
            # bare form: only the expected value itself, never a neighbour in the window
            if bare_ok and t not in a and accept_v2(e, t, TAU, G, whole=True):
                a = a + [t]; bare_hits.append(o["i"])
            # best margin per accepted value (guard passed), so a stricter bar can be set offline
            sc = {str(v): max(x for x, y in pairs(e, v, whole=(bare_ok and v == t)) if y >= G) for v in a}
            return a, [c["free"] for c in e["chains"]][:2], sc
        full, ffree, fsc = acc(im)
        singles = [acc(im.crop(pad(b, W, H))) for b in polys[o["crop"]]]
        js = [acc(j) for j in joins(im, polys[o["crop"]])]
        bsc = {}
        for _, _, sc in singles + js:
            for v, x in sc.items():
                bsc[v] = max(bsc.get(v, -1e9), x)
        res[o["crop"]] = {"i": o["i"], "full": full, "single": sorted({v for a, _, _ in singles for v in a}),
                          "join": sorted({v for a, _, _ in js for v in a}), "join_free": [f for _, f, _ in js],
                          "score_full": fsc, "score_box": bsc,
                          "accepted": sorted(set(full) | {v for a, _, _ in singles for v in a} | {v for a, _, _ in js for v in a})}
    for v in res.values():
        v["bare_used"] = v["i"] in bare_hits
    (D / "stack-reads.json").write_text(json.dumps(res, indent=0))
    print("read", len(res))
