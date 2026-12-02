#!/usr/bin/env python3
"""Draw the frame325 result on a sheet's overview PNG (local). usage: frame325_draw.py <sheet-uuid> <out.png>
Green = neat line, orange = band line, red = outer border, blue = v3 box centres (top/bottom), dashed grey = v2 box."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent))
import frame325 as F
from indochine325_labels import label_boxes_v2

def draw(u, out, scale_up=1):
    r, im = F.load_sheet(u)
    fr = F.find_frame(r, im)
    pic = Image.fromarray(im.astype("uint8")).convert("RGB")
    d = ImageDraw.Draw(pic)
    Hh, Ww = im.shape
    col = {"neat": (0, 170, 0), "mid": (255, 140, 0), "outer": (230, 0, 0)}
    for s, ln in fr.get("side_lines", {}).items():
        for q, c in col.items():
            l = ln.get(q)
            if not l: continue
            if s in "TB":
                d.line([(0, l[0] + l[1] * (0 - Ww / 2)), (Ww, l[0] + l[1] * (Ww / 2))], fill=c, width=1)
            else:
                d.line([(l[0] + l[1] * (0 - Hh / 2), 0), (l[0] + l[1] * (Hh / 2), Hh)], fill=c, width=1)
    k = fr.get("k", r["size"][0] / Ww)
    for name, sides in label_boxes_v2(r).items():
        if not name.startswith("lon"): continue
        for side, b in sides:
            d.rectangle([v / k for v in b], outline=(150, 150, 150))
    v3, used = F.label_boxes_v3(r, fr, im)
    for name, sides in v3.items():
        if used.get(name) != "v3": continue
        for side, b in sides:
            d.rectangle([v / k for v in b], outline=(0, 90, 255), width=2)
    pic.save(out)
    return fr
if __name__ == "__main__":
    f = draw(sys.argv[1], sys.argv[2]); print(f["pass"], f["reason"], f.get("checks"))
