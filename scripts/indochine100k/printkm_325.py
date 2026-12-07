#!/usr/bin/env python3
"""1st edition (series 325): read the printed km at the frame corners against each sheet's cell. Rule: place-61-325.md
('Printed-km check'). Local only.

    VMA_TILES_R2=1 python3 printkm_325.py fetch   # corner crops for the on-grid live sheets (tiles host only)
    python3 printkm_325.py sheets                 # contact sheets with the expected km drawn on, for reading"""
import json, os, sys
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve()
ROOT = HERE.parents[2] / "work/indochine-100k"
O = ROOT / "offgrid-325"
K = O / "printkm"
CW, CH = 37.5, 50.0
ODD7 = ["Phu - Diên (W)", "Mu-Gia (E)", "Phu - Tinh - Gia (W)", "Song- Khone (E)", "Van - Yên (E)", "Viêt - Trì (W)", "Muong- Phine (W)"]


def todo():
    """[(id, name, cell, source, frame-or-None)] for the 140 sheets."""
    G = json.loads((ROOT / "place-61-325/grid-place.json").read_text())
    live = json.loads((ROOT / "first-325/live.json").read_text())
    names = json.loads((O / "names/list.json").read_text())["sheets"]
    read = {r["sheet"] for r in names}
    fr = {k: v["frame"] for k, v in json.loads((O / "found-snapped.json").read_text()).items() if v["frame"]}
    fr.update({k: v["frame"] for k, v in json.loads((ROOT / "v3-test-325/points.json").read_text())["sheets"].items()})
    fr.update({k: v["frame"] for k, v in json.loads((O / "click/points.json").read_text())["sheets"].items()})
    out, moved = [], set()
    for f in ["move-test15.json", "move-eye.json", "move-click17.json"]:
        for r in json.loads((O / f).read_text())["rows"]:
            if not r["held"] and r["id"] not in read:
                out.append((r["id"], r["name"], tuple(r["cell"]), "moved", fr[r["id"]])); moved.add(r["id"])
    for r in G["live_159"]:
        if r["worst_km"] <= 0.5 and r["name"] not in ODD7 and r["id"] not in moved:
            feats = live["ann"][r["id"]]["items"][0]["body"]["features"]
            pts = sorted((f["properties"]["resourceCoords"] for f in feats), key=lambda p: p[1])
            tl, tr = sorted(pts[:2])
            out.append((r["id"], r["name"], tuple(r["cell"]), "on-grid", {"top left": [tl[0] / 2, tl[1] / 2], "top right": [tr[0] / 2, tr[1] / 2]}))
    return out


BOX = {"top left": (-140, -90, 400, 130), "top right": (-260, -90, 400, 140)}     # half px: dx, dy, w, h


def fetch():
    assert os.environ.get("VMA_TILES_R2") == "1", "set VMA_TILES_R2=1"
    import requests
    sys.path.insert(0, str(HERE.parents[2] / "work/core"))
    from vma_core import iiif as I
    real, count = requests.get, [0]

    def only(url, *a, **k):
        assert url.startswith("https://tiles.maparchive.vn/"), f"refused: {url}"
        count[0] += 1
        return real(url, *a, **k)
    requests.get = only
    get = I._vma_get

    def only_s(url, *a, **k):
        assert url.startswith("https://tiles.maparchive.vn/"), f"refused: {url}"
        return get(url, *a, **k)
    I._vma_get = only_s
    K.mkdir(parents=True, exist_ok=True)
    base = {s["id"]: s["iiif_image"] for s in json.loads((ROOT / "first-325/live.json").read_text())["first"]}
    rows = [t for t in todo() if t[3] == "on-grid"]
    size = {}
    for n, (sid, name, cell, src, f) in enumerate(rows, 1):
        for c, (dx, dy, w, h) in BOX.items():
            out = K / f"{sid}.{c.replace(' ', '_')}.jpg"
            if out.exists():
                continue
            x, y = f[c]
            if sid not in size:
                info = I.get_image_info(base[sid]); size[sid] = (info["width"], info["height"])
            W, H = size[sid]
            X0, Y0 = max(0, int(2 * (x + dx))), max(0, int(2 * (y + dy)))
            X1, Y1 = min(W, int(2 * (x + dx + w))), min(H, int(2 * (y + dy + h)))
            try:
                im = I.fetch_crop_level0(base[sid], X0, Y0, X1 - X0, Y1 - Y0, (X1 - X0) // 2)
            except RuntimeError as e:
                print("FAILED", name, c, str(e)[:80], flush=True)
                continue
            im.convert("RGB").save(out, quality=90)
        print(n, name, "| requests so far:", count[0], flush=True)


def crop(sid, src, f, c):
    if src == "on-grid":
        p = K / f"{sid}.{c.replace(' ', '_')}.jpg"
        return Image.open(p).convert("RGB") if p.exists() else Image.new("RGB", (400, 140), "grey")
    pic = next(p for p in [O / "pictures" / f"{sid}.jpg", ROOT / "v3-test-325/pictures" / f"{sid}.jpg"] if p.exists())
    dx, dy, w, h = BOX[c]
    x, y = f[c]
    return Image.open(pic).convert("RGB").crop((int(x) + dx, int(y) + dy, int(x) + dx + w, int(y) + dy + h))


def sheets():
    rows = todo()
    per = 10
    for p in range(0, len(rows), per):
        o = Image.new("RGB", (800, 160 * per), "white")
        d = ImageDraw.Draw(o)
        for i, (sid, name, cell, src, f) in enumerate(rows[p:p + per]):
            x, y = cell
            for j, c in enumerate(BOX):
                im = crop(sid, src, f, c).resize((400, 140))
                o.paste(im, (400 * j, 160 * i + 18))
            d.text((4, 160 * i + 2), f"#{p + i} {name}  [{src}]  expect: left x {abs(x):g}  right x {abs(x + CW):g}  top y {abs(y + CH):g}", fill=(200, 0, 0))
        o.save(K / f"sheet-{p // per:02d}.jpg", quality=88)
    (K / "index.json").write_text(json.dumps([dict(n=i, id=r[0], name=r[1], cell=r[2], src=r[3]) for i, r in enumerate(rows)], indent=1, ensure_ascii=False))
    print(len(rows), "sheets")


if __name__ == "__main__":
    {"fetch": fetch, "sheets": sheets}[sys.argv[1]]()
