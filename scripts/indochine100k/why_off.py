"""Diagnosis after the blind tests (15 December, development): the river check's nine windows kept for every public sheet,
so a sheet that disagrees with itself can be seen. Local data only; nothing is moved.
  PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/indochine100k/why_off.py windows
Run from the vma-indochine root."""
import json, sys
from multiprocessing import get_context
import numpy as np
from scipy import ndimage as ndi
import river_check as RC, river_sweep as RS

G = {}

def one(r):
    L, lines, box, pics = G["data"]; sid = r["sheet"]
    blue, inside, origin = RC.on_ground(L[r["ed"]]["ann"][sid], pics[sid]); (x0, y1), (ny, nx) = origin, blue.shape
    near = np.where((box[:, 0] < x0 + nx * RC.CELL + 3000) & (box[:, 2] > x0 - 3000) & (box[:, 1] < y1 + 3000) & (box[:, 3] > y1 - ny * RC.CELL - 3000))[0]
    if not len(near): return sid, [None] * 9
    ref = RC.draw_lines([lines[i] for i in near], box[near], origin, blue.shape)
    return sid, [None if w is None else [float(w[0]), float(w[1])] for w in RC.windows(blue, inside, ref, RS.ST)]

def windows():
    out = RC.W / "windows-all.json"
    G["data"] = RS.load()
    S = json.loads((RC.W / "sweep.json").read_text()); todo = [r for r in S if r["sheet"] in G["data"][3]]
    got = {}
    with get_context("fork").Pool(4) as pool:
        for n, (sid, w) in enumerate(pool.imap_unordered(one, todo, chunksize=2), 1):
            got[sid] = w
            if n % 50 == 0: print(n, "of", len(todo), flush=True)
    out.write_text(json.dumps(got))
    same = sum((RS.verdict(got[r["sheet"]]) is None) == ("off" not in r) for r in todo)
    print("sheets", len(todo), "| same answered/cannot-tell as the sweep:", same)

if __name__ == "__main__":
    {"windows": windows}[sys.argv[1]]()
