#!/usr/bin/env python3
"""Montage of top-left and bottom-right corner views (found frame lines drawn) for a list of sheet-id prefixes.
usage: frame325_montage.py out.png prefix [prefix ...]   (neat green, band orange, outer red; title = pass flag)"""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent))
import frame325 as F
R = json.loads((F.REPO / "work/indochine-100k/frame325-results.json").read_text())
def tile(u, w=230, z=2):
    r, im = F.load_sheet(u); v = R[u]; Hh, Ww = im.shape
    pic = Image.fromarray(im.astype("uint8")).convert("RGB"); d = ImageDraw.Draw(pic)
    col = {"neat": (0, 200, 0), "mid": (255, 140, 0), "outer": (255, 0, 0)}
    for s, ln in v.get("side_lines", {}).items():
        for q, c in col.items():
            l = ln.get(q)
            if not l: continue
            if s in "TB": d.line([(0, l[0] - l[1] * Ww / 2), (Ww, l[0] + l[1] * Ww / 2)], fill=c)
            else: d.line([(l[0] - l[1] * Hh / 2, 0), (l[0] + l[1] * Hh / 2, Hh)], fill=c)
    a = pic.crop((0, 0, w, w)).resize((w * z, w * z)); b = pic.crop((Ww - w, Hh - w, Ww, Hh)).resize((w * z, w * z))
    t = Image.new("RGB", (w * z * 2 + 2, w * z + 14), "white"); t.paste(a, (0, 14)); t.paste(b, (w * z + 2, 14))
    ImageDraw.Draw(t).text((2, 1), f"{u[:8]} pass={v['pass']} nobc={v.get('pass_without_bc_check')}", fill=(0, 0, 0))
    return t
ids = [next(u for u in R if u.startswith(p)) for p in sys.argv[2:]]
ts = [tile(u) for u in ids]; tw, th = ts[0].size; cols = 2
m = Image.new("RGB", (tw * cols, th * ((len(ts) + cols - 1) // cols)), "white")
for i, t in enumerate(ts): m.paste(t, ((i % cols) * tw, (i // cols) * th))
m.save(sys.argv[1])
