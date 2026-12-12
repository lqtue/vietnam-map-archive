"""Reproduce each 2nd-edition producer as a stage: back up its outputs, remove them (resume scripts would skip), run,
compare byte for byte, restore the backup on any difference or failure. Results -> repro561.json (scratchpad)."""
import json, shutil, sys, time, traceback
from pathlib import Path
sys.path.insert(0, "/Users/airm1/Work/Projects/vma-indochine/work/placement")
from vma_place import stage
from vma_place.record import Run
REPO = Path("/Users/airm1/Work/Projects/vma-indochine"); MAIN = Path("/Users/airm1/Work/Projects/vietnam-map-archive")
W, MW, PL, IX = REPO / "work/indochine-100k", MAIN / "work/indochine-100k", REPO / "scripts/placement", REPO / "scripts/indochine100k"
VLM, TRAIN = str(MAIN / "work/ocr/.venv-local-vlm/bin/python"), str(MAIN / "work/ocr/.venv-train/bin/python")
IDS = str(REPO / "work/placement/inputs/margin-ids-561.json")
S = [  # name, version, script, cwd, outputs, args, python, env
 ("grid-ruler", "S6-grid-ruler", PL / "grid_ruler_561.py", REPO, [W / "grid-ruler-561.json"], [], None, None),
 ("ticks", "tick-reader-v3", IX / "run_v3_all.py", MAIN, [MW / "tick-v3-all/accepts.json"],
  [str(MW / "tick-harvest-all"), str(MW / "tick-v3-all/accepts.json")], TRAIN, {"NN_WEIGHTS": str(MW / "tick-nn3/weights.pt")}),
 ("relief-0", "relief-fit", IX / "grid_terrain_561.py", MAIN, [W / "terrain-grid-561.part0.json"], ["fit", "--shard", "0", "2"], None, None),
 ("relief-1", "relief-fit", IX / "grid_terrain_561.py", MAIN, [W / "terrain-grid-561.part1.json"], ["fit", "--shard", "1", "2"], None, None),
 ("margin-read", "margin-reader", PL / "margin_read_561.py", REPO, [W / "margin-reads-561.json"], [IDS], VLM, None),
 ("diagram-box-ocr", "diagram-box-reader", PL / "diagram_box_ocr_561.py", REPO, [W / "diagram-box-reads-561.json"], [IDS], VLM, None),
 ("diagram-fit", "diagram-fit", PL / "diagram_fit_561.py", REPO, [W / "diagram-fit-561.json"], ["fit"], None, None),
 ("margin-cell3", "misfile-check-3", PL / "margin_cell3_561.py", REPO, [W / "margin-cell3-561.json"], [], None, None),
]
only = set(sys.argv[1:])
B = Path(__file__).resolve().parents[1] / "cache/repro561-backup"; B.mkdir(parents=True, exist_ok=True)
LOG = Path(__file__).resolve().parents[1] / "repro-561.json"
res = json.loads(LOG.read_text()) if LOG.exists() else {}
R = Run(Path(__file__).resolve().parents[1] / "cache/repro561-run")
for name, ver, script, cwd, outs, args, py, env in S:
    if only and name not in only: continue
    if res.get(name, {}).get("identical"): continue
    bk = [B / f"{name}.{i}" for i in range(len(outs))]
    for o, b in zip(outs, bk): shutil.copy2(o, b); o.unlink()
    t = time.time()
    try:
        stage.script(R, name, ver, script, cwd, outs, [REPO, MAIN], args, python=py, env=env)
        same = [o.exists() and o.read_bytes() == b.read_bytes() for o, b in zip(outs, bk)]
        err = None
    except Exception:
        same, err = [False], traceback.format_exc()[-800:]
    if not all(same):
        for o, b in zip(outs, bk): shutil.copy2(b, o)
        (stage.CACHE / f"{name}.json").unlink(missing_ok=True)
    res[name] = {"identical": all(same), "minutes": round((time.time() - t) / 60, 1), "error": err}
    LOG.write_text(json.dumps(res, indent=1)); print(name, res[name], flush=True)
