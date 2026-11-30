"""Crop every interior graticule tick on every sheet, both axes, both sides. No reading, no Gemini.

Run from the main checkout (relative paths, .env), with the OCR venv:
  VMA_TILES_R2=1 work/ocr/.venv/bin/python <worktree>/scripts/indochine100k/harvest_all_ticks.py [map id ...]

The audit stops an axis at its first failed tick, so the first harvest never cropped most ticks
(latitude was never tried on 131 of 360 sheets). This one tries all ticks at 0.1-grade steps,
inset 1% from the frame edge, and does not stop on a failure. Crops are written with the audit's own
tick_label window (the wider one), so they are not the same pixels as tick-harvest/crops/ (which the
hand labels point at); output goes to work/indochine-100k/tick-harvest-all/ and never touches the old
folder. A read is not tried here: crops are read later, in parallel, with the current reader.
Resumable by sheet. HARVEST_REVERSE=1 walks from the end into a second csv (two workers).
Stops after 25 failed sheets in a row (the Workers daily quota shows up as errors)."""
import csv, importlib.util, math, os, re, sys, traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, "work/ocr/scripts")
sys.path.insert(0, str(HERE))
spec = importlib.util.spec_from_file_location("ig", HERE / "indochine100k_georef.py")
ig = importlib.util.module_from_spec(spec); sys.modules["ig"] = ig
spec.loader.exec_module(ig)
from dotenv import load_dotenv
load_dotenv(".env")  # VMA_IIIF_KEY may live in the main checkout's gitignored .env
if not os.environ.get("VMA_IIIF_KEY"):
    print("warning: VMA_IIIF_KEY is not set; iiif.maparchive.vn will probably answer 429", flush=True)
# Fail closed: a bulk job must not spend the Worker's free daily quota, which the public site shares.
import collections
from urllib.parse import urlparse
import requests
_real_get = requests.get
HOSTS = collections.Counter()


def _guarded_get(url, *a, **k):
    host = urlparse(url).netloc
    HOSTS[host] += 1
    if host == "iiif.maparchive.vn":
        raise RuntimeError("blocked: bulk jobs use tiles.maparchive.vn (set VMA_TILES_R2=1), never the Worker host")
    return _real_get(url, *a, **k)


requests.get = _guarded_get
if not os.environ.get("VMA_TILES_R2"):
    sys.exit("set VMA_TILES_R2=1: this job must read tiles from R2, not the Worker")
import gemini_client as G
G.extract_labels = lambda *a, **k: {"value": ""}  # never call Gemini

OUT = Path("work/indochine-100k/tick-harvest-all")
CROPS = OUT / "crops"; CROPS.mkdir(parents=True, exist_ok=True)
REV = os.environ.get("HARVEST_REVERSE")
CSV = OUT / ("attempts-b.csv" if REV else "attempts.csv")
ALL = [OUT / "attempts.csv", OUT / "attempts-b.csv"]
FIELDS = ["map_id", "name", "side", "axis", "target", "crop", "stage"]
STEP, INSET, MAX_ERRORS = 0.1, 0.01, 25

ctx = {"id": None, "target": None, "side": None, "axis": None, "image": None}


def save_instead_of_read(image, axis=None, expected=None):
    ctx["image"] = image
    return None


ig.read_grade = save_instead_of_read


def ticks(low, high):
    return [round(i * STEP, 3) for i in range(math.ceil(low / STEP), math.floor(high / STEP) + 1)
            if INSET <= (i * STEP - low) / (high - low) <= 1 - INSET]


def sheet_rows(mid, row, records, saved):
    """Yield one dict per tick tried on this sheet."""
    box, err = ig.record_box(row, records)
    if err:
        yield {"stage": f"record: {err}"}
        return
    base = row["iiif_image"] or f"https://iiif.maparchive.vn/iiif/{mid}"
    info = ig.T.get_image_info(base)
    W, H = info["width"], info["height"]
    rough = ig.frame(base, W, H)
    corners, lines = saved["corners"], saved["lines"]
    west_g, east_g = [(box[k] - ig.PARIS) / ig.GRADE for k in ("west", "east")]
    north_g, south_g = [box[k] / ig.GRADE for k in ("north", "south")]
    for axis, sides in (("longitude", "TB"), ("latitude", "LR")):
        values = ticks(west_g, east_g) if axis == "longitude" else ticks(south_g, north_g)
        for side in sides:
            d, origin, step, a0 = ig.frame_strip(base, side, rough, W, H, full_along=True)
            start, end = (("NW", "NE") if side == "T" else ("SW", "SE") if side == "B"
                          else ("NW", "SW") if side == "L" else ("NE", "SE"))
            for target in values:
                fraction = ((target - west_g) / (east_g - west_g) if axis == "longitude"
                            else (north_g - target) / (north_g - south_g))
                coordinate = 0 if axis == "longitude" else 1
                approx = corners[start][coordinate] + fraction * (corners[end][coordinate] - corners[start][coordinate])
                rim = lines[side]["m"] * approx + lines[side]["c"]
                tick = ig.locate_tick(d, approx - a0, (rim - origin) * step)
                if tick is None:
                    yield {"side": side, "axis": axis, "target": target, "stage": "no tick found"}
                    continue
                position = a0 + tick
                rim_at_tick = lines[side]["m"] * position + lines[side]["c"]
                ctx["image"] = None
                ig.tick_label(d, tick, (rim_at_tick - origin) * step, axis, side)
                if ctx["image"] is None:
                    yield {"side": side, "axis": axis, "target": target, "stage": "crop too small"}
                    continue
                crop = f"{mid}_{side}_{axis}_{target}.png"
                ctx["image"].save(CROPS / crop)
                yield {"side": side, "axis": axis, "target": target, "crop": crop, "stage": "cropped"}


def done_ids():
    """Sheets finished. A sheet that errored is retried on the next run."""
    return {r["map_id"] for f in ALL if f.exists() for r in csv.DictReader(f.open())
            if not r["stage"].startswith("sheet error")}


def main():
    records = ig.catalogue()
    dbrows = {r["id"]: r for r in ig.rows()}
    ids = sys.argv[1:] or sorted(f.stem for f in ig.WORK.glob("*.json")
                                 if re.fullmatch(r"[0-9a-f-]{36}", f.stem))
    done = done_ids()
    todo = [i for i in (ids[::-1] if REV else ids) if i not in done]
    new = not CSV.exists()
    errors_in_a_row = 0
    with CSV.open("a", newline="") as fh:
        w = csv.DictWriter(fh, FIELDS)
        if new:
            w.writeheader()
        for n, mid in enumerate(todo, 1):
            if REV and mid in done_ids():
                break  # the other worker got here
            saved = ig.json.loads((ig.WORK / f"{mid}.json").read_text())
            name = saved.get("name")
            out = []
            if mid not in dbrows or not all(k in saved for k in ("lines", "corners", "wgs84")):
                out.append({"stage": "sheet skipped (no saved placement or row)"})
            else:
                try:
                    for r in sheet_rows(mid, dbrows[mid], records, saved):
                        out.append(r)
                        errors_in_a_row = 0
                except BaseException as e:
                    if isinstance(e, KeyboardInterrupt):
                        raise
                    traceback.print_exc()
                    out = [{"stage": f"sheet error: {type(e).__name__}"}]  # drop partial rows; retried on resume
                    errors_in_a_row += 1
            for r in out:
                w.writerow({"map_id": mid, "name": name, **r})
            fh.flush()
            if errors_in_a_row >= MAX_ERRORS:
                print(f"stopped: {MAX_ERRORS} sheets in a row failed; quota or network?", flush=True)
                sys.exit(1)
            if n % 10 == 0:
                print(f"harvest: {n}/{len(todo)} sheets; requests by host {dict(HOSTS)}", flush=True)
    print(f"harvest done; requests by host {dict(HOSTS)}", flush=True)


main()
