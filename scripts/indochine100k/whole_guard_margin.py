"""Margins of the picked parameters on the attack crops (guard forced on lists them) and on the whole-grade-only labels
the guard lets through: ink counts against the limit max_ink*h^2, ignoring the second-line and cover tests.
work/ocr/.venv-train/bin/python whole_guard_margin.py '<params json>'   (main checkout)"""
import json, sys
from pathlib import Path
import tick_whole_guard as wg
p = {**wg.PARAMS, **json.loads(sys.argv[1])}
G = Path("work/indochine-100k/whole-guard")
def show(tag, name, e):
    for f in e["guard"]:
        ok, cover, ib, ir, _ = wg.guard_ok(f, p, True)
        lim = p["max_ink"] * f["h"] ** 2
        print(f"{tag} {name[:40]} cover={cover} second={f['second']} ink_below={ib} ink_right={ir} limit={lim:.0f} -> ok={ok}")
for r in json.loads((G / "reads-val-v3g.json").read_text()):
    for kind in ("read", "masked"):
        pass
atk = {"g1": ["559ba082", "b3d24e3f", "a8039626"], "g2": ["85967c9c", "8289d9a6"]}
for g, ids in atk.items():
    reads = json.loads((G / f"reads-{g}-v3g.json").read_text())
    for c, e in reads.items():
        if c[:8] in ids and any(x in c for x in ("117.4", "21.2", "24.4", "113.4", "116.2")):
            show(g, c, e)
for r in json.loads((G / "reads-val-v3g.json").read_text()):
    n = Path(r["crop"]).name
    if any(x in n for x in ("c4a278c5-dc5d-4375-879b-2a7bc95f68ad_R_latitude_12.8", "8fcd3ac5-7661-4284-9e43-d9dbcd5213fc_T_longitude_115.2", "8fcd3ac5-7661-4284-9e43-d9dbcd5213fc_L_latitude_24.0", "6e9b839f-2294-4307-b8f3-e38544e21907_R_latitude_21.0")):
        show("val", n, r["read"])
