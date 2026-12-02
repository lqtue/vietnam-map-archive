"""Seeded random 20 of each suspect set (label survives masking; chain 0 is not the label) as contact sheets in <dir>.
PYTHONPATH=<this dir> work/ocr/.venv-train/bin/python diagnose_nn_sample.py <dir>  (from the main checkout)"""
import sys, random, numpy as np, torch
from pathlib import Path
from PIL import Image, ImageDraw
D=str(Path(__file__).with_name("diagnose_nn.py"))
sys.argv=[sys.argv[0], sys.argv[1]]
exec(open(D).read().split("n1 = net1")[0])
import tick_locate
net1 = load("work/indochine-100k/tick-nn/weights.pt"); SP=Path(sys.argv[1])
surv, wrong0 = [], []
for p, r in rows():
    axis, target = r["axis"], float(r["target"])
    g = np.array(Image.open(p).convert("L")); cands = candidates(g, axis)
    if not cands: continue
    ok = (text_for(target), text_for(target, True))
    with torch.no_grad():
        reads = [decode(net1(tensor(label_region(g, ch))[None])[:, 0])[0] for ch in cands]
        mg = np.array(masked(Image.fromarray(g), axis).convert("L"))
        mreads = [decode(net1(tensor(label_region(mg, ch))[None])[:, 0])[0] for ch in candidates(mg, axis)]
    if reads[0] not in ok and any(x in ok for x in reads[1:]): wrong0.append((p, target, [tick_locate.box(c) for c in cands], reads))
    if any(x in ok for x in mreads): surv.append((p, target, mg))
rng = random.Random(20261201)
def sheet(items, name, draw):
    ims = []
    for it in items:
        im = draw(it).convert("RGB"); im.thumbnail((400, 260)); ims.append(im)
    out = Image.new("RGB", (5*404, 4*264), "white")
    for k, im in enumerate(ims):
        out.paste(im, ((k%5)*404, (k//5)*264)); ImageDraw.Draw(out).text(((k%5)*404+3, (k//5)*264+3), str(k), fill="red")
    out.save(SP/name)
def d_surv(it): return Image.fromarray(it[2])
def d_wrong(it):
    im = Image.open(it[0]).convert("RGB"); dr = ImageDraw.Draw(im)
    for j, b in enumerate(it[2]): dr.rectangle(b, outline="red" if j == 0 else "blue", width=3)
    return im
s1 = rng.sample(surv, 20); s2 = rng.sample(wrong0, 20)
sheet(s1, "sample-surv.png", d_surv); sheet(s2, "sample-wrong0.png", d_wrong)
for k, it in enumerate(s1): print("surv", k, it[0].name, it[1])
for k, it in enumerate(s2): print("wrong0", k, it[0].name, it[1], it[3])
print(len(surv), len(wrong0))
