#!/usr/bin/env python3
"""Witness check: 10 sheets (random.Random(20261217).sample(final,10)); for each, a 2x2 montage of 3x crops (120 px window,
shown 360 px) around the four NEATLINE truth corners, marked with a cross (centre gap). Files in work/l7014-gates/witness/."""
import json, random, sys
from pathlib import Path
import numpy as np
from osgeo import gdal
from PIL import Image, ImageDraw
gdal.UseExceptions()
W = Path("work/l7014-gates"); OUT = W / "witness"; OUT.mkdir(exist_ok=True)
final = json.loads((W / "final.json").read_text())["final"]; T = json.loads((W / "truth.json").read_text())
pick = random.Random(20261217).sample(final, 10)
R = 60
for s in pick:
    ds = gdal.Open(str(W / "pdf" / f"{s}.pdf")); tiles = []
    for k in ("NW", "NE", "SE", "SW"):
        x, y = T[s]["neatline_px"][k]; x0, y0 = int(round(x)) - R, int(round(y)) - R
        a = ds.ReadAsArray(max(x0, 0), max(y0, 0), 2 * R, 2 * R)  # edge sheets: corners are well inside the raster
        img = Image.fromarray(np.moveaxis(a, 0, -1).astype("uint8")).resize((360, 360), Image.NEAREST)
        d = ImageDraw.Draw(img); cx, cy = (x - x0) * 3, (y - y0) * 3
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            d.line([cx + dx * 8, cy + dy * 8, cx + dx * 40, cy + dy * 40], fill=(255, 0, 0), width=1)
        d.text((4, 4), k, fill=(255, 0, 0)); tiles.append(img)
    m = Image.new("RGB", (730, 730), "white")
    for i, t in enumerate(tiles): m.paste(t, ((i % 2) * 370, (i // 2) * 370))
    # order on screen: NW NE / SE SW
    m.save(OUT / f"{s}.png"); print(s)
