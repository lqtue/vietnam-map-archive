"""Check: does the label survive masked()? Is chain 0 the label? Saves 6 below-label negatives to <dir>/frag.
PYTHONPATH=<this dir> work/ocr/.venv-train/bin/python diagnose_nn_mask.py <out dir>  (from the main checkout)"""
import sys, collections, numpy as np, torch
from pathlib import Path
from PIL import Image
sys.argv=[sys.argv[0], sys.argv[1]]
exec(open(str(Path(__file__).with_name("diagnose_nn.py"))).read().split("n1 = net1")[0])
import tick_locate
net1 = load("work/indochine-100k/tick-nn/weights.pt")
SP=Path(sys.argv[1]); (SP/"frag").mkdir(exist_ok=True)
c = collections.Counter(); nf = 0
for p, r in rows():
    axis, target = r["axis"], float(r["target"])
    g = np.array(Image.open(p).convert("L")); cands = candidates(g, axis)
    if not cands: continue
    c["crops with a chain"] += 1
    full, whole = text_for(target), text_for(target, True)
    mg = np.array(masked(Image.fromarray(g), axis).convert("L")); mc = candidates(mg, axis)
    with torch.no_grad():
        reads = [decode(net1(tensor(label_region(g, ch))[None])[:, 0])[0] for ch in cands]
        mreads = [decode(net1(tensor(label_region(mg, ch))[None])[:, 0])[0] for ch in mc]
    if reads[0] in (full, whole): c["chain 0 reads as the target"] += 1
    elif any(x in (full, whole) for x in reads[1:]): c["another chain reads as the target (chain 0 is not the label)"] += 1
    if any(x in (full, whole) for x in mreads): c["target still readable after masking"] += 1
    bx = tick_locate.box(cands[0]); pad = bx[3]-bx[1]
    for other in cands[1:]:
        ob = tick_locate.box(other)
        if (ob[0] > bx[2] + pad or ob[2] < bx[0] - pad or ob[1] > bx[3] + 2 * pad or ob[3] < bx[1] - pad) and ob[1] >= bx[3] and ob[1]-bx[3] < 4*pad and not (ob[0] > bx[2]+pad or ob[2] < bx[0]-pad) and nf < 6:
            Image.fromarray(label_region(g, other)).save(SP/f"frag/{nf}.png"); Image.fromarray(g).save(SP/f"frag/{nf}-crop.png"); nf += 1
print(dict(c))
