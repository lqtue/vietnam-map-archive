"""Record every printed-tick attempt the audit makes, with the local reader only.

Run from the main checkout (relative paths, .env):
  python <worktree>/scripts/indochine100k/harvest_ticks.py [map id ...]
Resumable: sheets already in attempts.csv are skipped. Gemini is stubbed (never called).
Reads the catalogue from Supabase and IIIF images; writes only under work/indochine-100k/tick-harvest/.
"""
import csv, importlib.util, re, sys, traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, "work/ocr/scripts")
sys.path.insert(0, str(HERE))
spec = importlib.util.spec_from_file_location("ig", HERE / "indochine100k_georef.py")
ig = importlib.util.module_from_spec(spec); sys.modules["ig"] = ig
spec.loader.exec_module(ig)
import gemini_client as G
G.extract_labels = lambda *a, **k: {"value": ""}  # never call Gemini

OUT = Path("work/indochine-100k/tick-harvest")
CROPS = OUT / "crops"; CROPS.mkdir(parents=True, exist_ok=True)
import os
REV = os.environ.get("HARVEST_REVERSE")  # second worker: walk from the end into attempts-b.csv
CSV = OUT / ("attempts-b.csv" if REV else "attempts.csv")
ALL = [OUT / "attempts.csv", OUT / "attempts-b.csv"]
FIELDS = ["map_id", "name", "side", "axis", "target", "crop", "local_value", "accepted", "stage"]
ig.AUDIT_FILE = OUT / "discard-audit.json"
if ig.AUDIT_FILE.exists():
    ig.AUDIT_FILE.unlink()

_rows = None
def cached_rows():
    global _rows
    _rows = _rows or real_rows()
    return _rows
real_rows = ig.rows; ig.rows = cached_rows

ctx = {"id": None, "name": None, "log": []}

def emit(side, axis, target, crop, value, stage):
    ctx["log"].append({"map_id": ctx["id"], "name": ctx["name"], "side": side, "axis": axis,
                       "target": target, "crop": crop, "local_value": value,
                       "accepted": stage == "accepted", "stage": stage})

def caller_vars():
    f = sys._getframe(2).f_locals
    return f.get("side"), f.get("axis"), f.get("target")

real_locate, real_label, real_read = ig.locate_tick, ig.tick_label, ig.read_grade
seen = {}

def locate(d, a, r):
    out = real_locate(d, a, r)
    if out is None:
        side, axis, target = caller_vars()
        emit(side, axis, target, "", None, "no tick found")
    return out

def read(image):
    v = real_read(image)
    seen["image"], seen["value"] = image, v
    return v

def label(d, along, rim, axis, side):
    target = sys._getframe(1).f_locals.get("target")
    seen.clear()
    v = real_label(d, along, rim, axis, side)
    crop = ""
    if "image" in seen:
        crop = f"{ctx['id']}_{side}_{axis}_{target}.png"
        seen["image"].save(CROPS / crop)
        lv = seen["value"]
        stage = ("local read empty" if lv is None
                 else "accepted" if abs(lv - target) <= .015 else "local read rejected")
    else:
        lv, stage = None, "crop too small"
    emit(side, axis, target, crop, lv, stage)
    return v

ig.locate_tick, ig.tick_label, ig.read_grade = locate, label, read

def done_ids():
    return {r["map_id"] for f in ALL if f.exists() for r in csv.DictReader(f.open())}

def main():
    ids = sys.argv[1:] or sorted(f.stem for f in ig.WORK.glob("*.json")
                                 if re.fullmatch(r"[0-9a-f-]{36}", f.stem))
    done = done_ids()
    todo = [i for i in (ids[::-1] if REV else ids) if i not in done]
    new = not CSV.exists()
    with CSV.open("a", newline="") as fh:
        w = csv.DictWriter(fh, FIELDS)
        if new:
            w.writeheader()
        for n, mid in enumerate(todo, 1):
            if REV and mid in done_ids():
                break  # the other worker got here
            ctx.update(id=mid, name=None, log=[])
            try:
                ctx["name"] = ig.json.loads((ig.WORK / f"{mid}.json").read_text()).get("name")
                ig.audit(mid)
            except BaseException as e:  # SystemExit too: log and continue
                if isinstance(e, KeyboardInterrupt):
                    raise
                traceback.print_exc()
                ctx["log"].append({"map_id": mid, "name": ctx["name"], "stage": f"sheet error: {type(e).__name__}",
                                   "accepted": False})
            if not ctx["log"]:
                ctx["log"].append({"map_id": mid, "name": ctx["name"], "stage": "sheet skipped (no attempts)",
                                   "accepted": False})
            for r in ctx["log"]:
                w.writerow(r)
            fh.flush()
            if n % 10 == 0:
                print(f"harvest: {n}/{len(todo)} sheets", flush=True)
    print("harvest done", flush=True)

main()
