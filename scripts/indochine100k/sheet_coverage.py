"""Sheet-level coverage of the tick reader: replay every saved harvest crop with the current reader.

python3 sheet_coverage.py <tick-harvest dir> [reads.json]   (use the work/ocr/.venv interpreter)

Each row of attempts-merged.csv is one tick the audit tried: a sheet, an axis, an expected tick
value (target) taken from the sheet's record. A tick is verified when the reader's value is within
TOL of the target (a whole-grade read counts only when the target is that whole grade). Attempts
with no crop (no tick found, sheet skipped) are unverified. We report, per axis and for both axes,
how many of the sheets have >= 1 and >= 2 verified ticks, and write per-sheet results next to the
reads cache so the numbers can be rechecked."""
import csv
import json
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image

from false_accept import gate
from tick_reader import read_all


def one(args):
    path, axis = args
    return read_all(Image.open(path), axis)


def main():
    d = Path(sys.argv[1])
    cache = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("coverage-reads.json")
    rows = list(csv.DictReader((d / "attempts-merged.csv").open()))
    reads = json.loads(cache.read_text()) if cache.exists() else {}
    todo = {}
    for r in rows:
        f = d / "crops" / r["crop"]
        if r["crop"] and f.exists() and r["crop"] not in reads:
            todo[r["crop"]] = (f, r["axis"])
    if todo:
        with ProcessPoolExecutor(6) as ex:
            for k, v in zip(todo, ex.map(one, todo.values())):
                reads[k] = v
        cache.write_text(json.dumps(reads))
    verified = defaultdict(set)  # (map_id, axis) -> target values verified
    sheets = {r["map_id"] for r in rows}
    n_ticks = n_ok = n_crop = 0
    for r in rows:
        if r["stage"] == "sheet skipped (no attempts)":
            continue
        n_ticks += 1
        x = reads.get(r["crop"])
        if x is None:
            continue
        n_crop += 1
        if gate(x, float(r["target"])):
            n_ok += 1
            verified[(r["map_id"], r["axis"])].add(r["target"])
    print(f"sheets {len(sheets)}; ticks tried {n_ticks}, with a crop {n_crop}, verified {n_ok}")
    per = {}
    for ax in ("longitude", "latitude"):
        c = [len(verified.get((m, ax), ())) for m in sheets]
        per[ax] = dict(zip(sheets, c))
        print(f"{ax}: sheets with >=1 verified tick {sum(v >= 1 for v in c)}, >=2 {sum(v >= 2 for v in c)}")
    both1 = sum(per["longitude"][m] >= 1 and per["latitude"][m] >= 1 for m in sheets)
    both2 = sum(per["longitude"][m] >= 2 and per["latitude"][m] >= 2 for m in sheets)
    print(f"both axes: >=1 tick each {both1}, >=2 ticks each {both2} of {len(sheets)} sheets")
    cache.with_name(cache.stem + "-sheets.json").write_text(json.dumps(per))


if __name__ == "__main__":
    main()
