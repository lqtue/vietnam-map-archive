"""Exploratory (2026-12-02): which series-325 sheets pass longitude but fail latitude (candidate reader), and the off-target refusals.
python3 <this> <work/indochine-100k dir> <set dir name> <montage out dir>
Reads <set>/axis-cand.json (tick_sheet_count_325.py), draw.json, stack-reads.json. Writes one montage png per stuck sheet (its latitude
crops, as fetched, labelled with the reader result) into <montage out dir> (not committed: crops are third-party images) and prints the table."""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw
W = Path(sys.argv[1]); S = sys.argv[2]; OUT = Path(sys.argv[3]); OUT.mkdir(parents=True, exist_ok=True)
ax = json.loads((W / S / "axis-cand.json").read_text()); draw = json.loads((W / S / "draw.json").read_text())
reads = json.loads((W / S / "stack-reads.json").read_text())
ok = lambda s, a: len(ax.get(f"{s}|{a}", {"ok": []})["ok"]) >= 2 and ax.get(f"{s}|{a}", {"bad": 0})["bad"] == 0
sheets = sorted({o["sheet"] for o in draw})
stuck = [s for s in sheets if ok(s, "longitude") and not ok(s, "latitude")]
lat_only = [s for s in sheets if ok(s, "latitude") and not ok(s, "longitude")]
neither = [s for s in sheets if not ok(s, "latitude") and not ok(s, "longitude")]
print(f"sheets {len(sheets)}; both {sum(ok(s,'latitude') and ok(s,'longitude') for s in sheets)}; lon only (lat stuck) {len(stuck)}; lat only {len(lat_only)}; neither {len(neither)}")
for s in stuck:
    a = ax.get(f"{s}|latitude", {"ok": [], "bad": 0, "n": 0})
    print(s[:8], "lat crops", a["n"], "confirmed", len(a["ok"]), "off-target", a["bad"])
    crops = [o for o in draw if o["sheet"] == s and o["axis"] == "latitude"]
    ims = []
    for o in crops:
        im = Image.open(W / S / "crops" / o["crop"]).convert("RGB"); im.thumbnail((420, 260))
        e = reads.get(o["crop"]); acc = e["accepted"] if e else None
        c = Image.new("RGB", (im.width, im.height + 16), "white"); c.paste(im, (0, 16))
        ImageDraw.Draw(c).text((2, 2), f"{o['name']} {o['side']} acc={acc}", fill="red"); ims.append(c)
    if not ims:
        continue
    cols = 3; rows = -(-len(ims) // cols); cw = max(i.width for i in ims); ch = max(i.height for i in ims)
    M = Image.new("RGB", (cols * cw, rows * ch), "white")
    for k, i in enumerate(ims):
        M.paste(i, ((k % cols) * cw, (k // cols) * ch))
    M.save(OUT / f"{s[:8]}.png")
print("off-target refusals:")
for s in sheets:
    for a_ in ("latitude", "longitude"):
        if ax.get(f"{s}|{a_}", {}).get("bad"):
            print(" ", s[:8], a_, ax[f"{s}|{a_}"])
