"""Corner finder v2: small U-Net heat map for the inner map corner (1st edition). Rule: docs/research/corner-finder2-325.md.
Images are flipped so the map lies to the lower right. Train on 'train', report on 'val'. Writes model.pt, val.json."""
import json, math, random, time, sys
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from PIL import Image, ImageFilter, ImageEnhance

torch.manual_seed(0); random.seed(0); np.random.seed(0)
DEV = "cuda" if torch.cuda.is_available() else "cpu"
ROOT = sys.argv[1] if len(sys.argv) > 1 else "/content/cf2"
LAB = json.load(open(f"{ROOT}/labels.json"))
CUT, LO, HI, SIG, EPOCHS = 384, 40, 344, 2.0, 60
IMGS = {f: np.asarray(Image.open(f"{ROOT}/img/{f}").convert("RGB")) for f in LAB}


def block(i, o):
    return nn.Sequential(nn.Conv2d(i, o, 3, padding=1), nn.BatchNorm2d(o), nn.ReLU(inplace=True),
                         nn.Conv2d(o, o, 3, padding=1), nn.BatchNorm2d(o), nn.ReLU(inplace=True))


class UNet(nn.Module):
    def __init__(s, c=(16, 32, 64, 96, 128)):
        super().__init__()
        s.d = nn.ModuleList([block(3, c[0])] + [block(c[i], c[i + 1]) for i in range(4)])
        s.u = nn.ModuleList([block(c[i + 1] + c[i], c[i]) for i in range(4)])
        s.out = nn.Conv2d(c[0], 1, 1)

    def forward(s, x):
        sk = []
        for i, b in enumerate(s.d):
            x = b(x if i == 0 else F.max_pool2d(x, 2))
            sk.append(x)
        for i in range(3, -1, -1):
            x = F.interpolate(x, size=sk[i].shape[-2:], mode="bilinear", align_corners=False)
            x = s.u[i](torch.cat([x, sk[i]], 1))
        return s.out(x)[:, 0]


def cut(img, x, y, ox, oy):
    a = img[oy:oy + CUT, ox:ox + CUT]
    return a, x - ox, y - oy


def rand_origin(x, y):
    ox = random.randint(max(0, math.ceil(x - HI)), min(600 - CUT, math.floor(x - LO)))
    oy = random.randint(max(0, math.ceil(y - HI)), min(600 - CUT, math.floor(y - LO)))
    return ox, oy


def augment(a):
    im = Image.fromarray(a)
    im = ImageEnhance.Contrast(im).enhance(random.uniform(0.7, 1.3))
    im = ImageEnhance.Brightness(im).enhance(random.uniform(0.85, 1.15))
    im = ImageEnhance.Color(im).enhance(random.uniform(0.6, 1.4))
    if random.random() < 0.3:
        im = im.filter(ImageFilter.GaussianBlur(random.uniform(0.3, 1.0)))
    return np.asarray(im)


def to_t(a):
    return torch.from_numpy(a.astype(np.float32) / 255.0).permute(2, 0, 1)


YY, XX = np.mgrid[0:CUT, 0:CUT]


def target(x, y):
    return torch.from_numpy(np.exp(-((XX - x) ** 2 + (YY - y) ** 2) / (2 * SIG ** 2)).astype(np.float32))


def peak(h):
    """h: (CUT, CUT) numpy logits -> (x, y, height) with 7x7 weighted refinement."""
    p = 1 / (1 + np.exp(-h))
    i = int(np.argmax(p)); y, x = divmod(i, CUT)
    y0, y1, x0, x1 = max(0, y - 3), min(CUT, y + 4), max(0, x - 3), min(CUT, x + 4)
    w = p[y0:y1, x0:x1]
    return float((w * XX[y0:y1, x0:x1]).sum() / w.sum()), float((w * YY[y0:y1, x0:x1]).sum() / w.sum()), float(p[y, x])


def predict(model, img, centre=(300, 300)):
    """4 cuts whose centres sit 50 px apart diagonally around the window centre (rule)."""
    out = []
    model.eval()
    with torch.no_grad():
        for dx, dy in ((-25, -25), (25, -25), (-25, 25), (25, 25)):
            ox = int(min(max(centre[0] + dx - CUT // 2, 0), 600 - CUT))
            oy = int(min(max(centre[1] + dy - CUT // 2, 0), 600 - CUT))
            h = model(to_t(img[oy:oy + CUT, ox:ox + CUT])[None].to(DEV))[0].cpu().numpy()
            x, y, ht = peak(h)
            out.append((x + ox, y + oy, ht))
    a = np.array(out)
    m = a[:, :2].mean(0)
    spread = float(np.max(np.hypot(a[:, 0] - m[0], a[:, 1] - m[1])))
    return float(m[0]), float(m[1]), spread, float(a[:, 2].mean())


if __name__ == "__main__":
    tr = [f for f, v in LAB.items() if v["part"] == "train"]
    va = [f for f, v in LAB.items() if v["part"] == "val"]
    model = UNet().to(DEV)
    opt = torch.optim.AdamW(model.parameters(), 2e-3, weight_decay=1e-4)
    steps = EPOCHS * math.ceil(len(tr) / 16)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, 2e-3, total_steps=steps)
    t0 = time.time(); step = 0
    for ep in range(EPOCHS):
        model.train(); random.shuffle(tr); tot = 0
        for b in range(0, len(tr), 16):
            X, Y = [], []
            for f in tr[b:b + 16]:
                v = LAB[f]; ox, oy = rand_origin(v["x"], v["y"])
                a, x, y = cut(IMGS[f], v["x"], v["y"], ox, oy)
                X.append(to_t(augment(a))); Y.append(target(x, y))
            X = torch.stack(X).to(DEV); Y = torch.stack(Y).to(DEV)
            lo = model(X)
            loss = F.binary_cross_entropy_with_logits(lo, Y, pos_weight=torch.tensor(200.0, device=DEV))
            opt.zero_grad(); loss.backward(); opt.step(); sched.step(); step += 1; tot += loss.item()
        if ep % 5 == 4 or ep == EPOCHS - 1:
            d = [math.hypot(*(np.array(predict(model, IMGS[f])[:2]) - [LAB[f]["x"], LAB[f]["y"]])) for f in va]
            print(ep, round(tot, 3), "val median", round(float(np.median(d)), 2), "p90", round(float(np.percentile(d, 90)), 1),
                  ">12", int(sum(x > 12 for x in d)), round(time.time() - t0), flush=True)
    torch.save(model.state_dict(), f"{ROOT}/model.pt")
    V = {}
    for f in va:
        x, y, sp, ht = predict(model, IMGS[f])
        V[f] = dict(x=x, y=y, spread=sp, height=ht, err=math.hypot(x - LAB[f]["x"], y - LAB[f]["y"]))
    json.dump(V, open(f"{ROOT}/val.json", "w"), indent=1)
    print("DONE", round(time.time() - t0), flush=True)
