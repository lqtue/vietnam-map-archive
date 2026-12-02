"""Figure 1 of the preprint: the label forms, one panel each, from crops already labelled blind.

cd ~/Work/Projects/vietnam-map-archive/work/indochine-100k
python3 <worktree>/scripts/indochine100k/make_fig1.py <worktree>/docs/paper-ticks/fig1-label-forms.png
Crops are shown as cut by the pipeline (no edit), scaled to one height. Local files only."""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

WT = Path(__file__).resolve().parents[2] / "work/indochine-100k"
H, PAD, TOP = 300, 24, 64
FONT = "/System/Library/Fonts/Helvetica.ttc"

def crop(labels, i, d):
    o = next(x for x in json.loads((WT / labels).read_text()) if x["i"] == i)
    return Image.open(Path(d) / o["crop"]).convert("RGB")

P = [  # (image, title, subtitle)
    (crop("tick-labels-blind300-3-checked.json", 39, "tick-harvest-all/crops"), "a  One line", "115G,60′ (gate 3 #39)"),
    (crop("tick-labels-blind300-adjudicated.json", 132, "tick-harvest-all/crops"), "b  Stacked", "21G over 20′ (gate 1 #132)"),
    (crop("tick-labels-blind300-3-checked.json", 0, "tick-harvest-all/crops"), "c  Whole grade only", "24G, (gate 3 #0)"),
    (crop("tick-labels-blind300-3-checked.json", 235, "tick-harvest-all/crops"), "d  Grid number beside a label", "1400 K above 23G,00′ (gate 3 #235)"),
    (crop("tick-labels-blind300-3-checked.json", 93, "tick-harvest-all/crops"), "e  No label", "frame only (gate 3 #93)"),
    (crop("tick-labels-325-lon-v2-claude.json", 150, "tick-325-blind/crops"), "f  Series 325, old box", "map interior, label missed"),
    (crop("tick-labels-325-lon-v2-claude.json", 150, "tick-325-lon-v2/crops"), "g  Series 325, wide box", "same tick: 114G,80′ outside the frame"),
]
ims = [im.resize((round(im.width * H / im.height), H)) for im, _, _ in P]
rows = [ims[:4], ims[4:]]
W = max(sum(i.width for i in r) + PAD * (len(r) + 1) for r in rows)
out = Image.new("RGB", (W, len(rows) * (H + TOP + PAD) + PAD), "white")
d = ImageDraw.Draw(out)
f1, f2 = ImageFont.truetype(FONT, 26), ImageFont.truetype(FONT, 20)
k = 0
for r, row in enumerate(rows):
    x, y = PAD, PAD + r * (H + TOP + PAD)
    for im in row:
        _, t, s = P[k]; k += 1
        d.text((x, y), t, font=f1, fill="black")
        d.text((x, y + 30), s, font=f2, fill=(80, 80, 80))
        out.paste(im, (x, y + TOP))
        d.rectangle((x, y + TOP, x + im.width - 1, y + TOP + H - 1), outline=(160, 160, 160))
        x += im.width + PAD
out.save(sys.argv[1], optimize=True)
print(sys.argv[1], out.size)
