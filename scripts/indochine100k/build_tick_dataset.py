"""Pack the tick-label dataset: hand labels, their crops, machine labels, reader outputs, checksums.

python3 build_tick_dataset.py <main checkout> <out dir> [--train-crops]

Writes to <out dir> (outside the repo; nothing is published by this script):
  crops/blind300/  the 300 blind crops (tick-harvest-all pixels), named by index: b000.png ...
  crops/dev/       the earlier hand-labelled crops (tick-harvest pixels), d000.png ...
  labels.csv       one row per hand-labelled crop (both sets)
  machine-labels.csv  training crops labelled by Tesseract attribution or by v2's own reads
  crops/train/     those training crops, only with --train-crops (about 1 GB)
  reads/           the frozen readers' raw outputs on the blind set (scored once)
  README.md        the datasheet (docs/research/tick-label-dataset.md)
  SHA256SUMS       every file above
"""
import csv
import hashlib
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
REPO = HERE.parents[2]
LAB = REPO / "work/indochine-100k"


def rel(path):
    """'tick-harvest-all/<name>' from 'work/indochine-100k/tick-harvest-all/crops/<name>'."""
    p = Path(path)
    return f"{p.parts[-3]}/{p.name}"


def sheet_info(main):
    info = {}
    for d in ("tick-harvest", "tick-harvest-all"):
        for f in sorted((main / "work/indochine-100k" / d).glob("attempts*.csv")):
            for r in csv.DictReader(f.open()):
                info.setdefault(r["map_id"], r["name"])
    return info


def main():
    main_co, out = Path(sys.argv[1]), Path(sys.argv[2])
    train = "--train-crops" in sys.argv
    W = main_co / "work/indochine-100k"
    out.mkdir(parents=True, exist_ok=True)
    names = sheet_info(main_co)
    rows = []
    blind = json.loads((LAB / "tick-labels-blind300-adjudicated.json").read_text())
    (out / "crops/blind300").mkdir(parents=True, exist_ok=True)
    for o in blind:
        f = f"b{o['i']:03d}.png"
        shutil.copy2(W / "tick-harvest-all/crops" / o["crop"], out / "crops/blind300" / f)
        rows.append({"set": "blind300", "file": f"crops/blind300/{f}", "source_crop": o["crop"],
                     "map_id": o["crop"][:36], "sheet": names.get(o["crop"][:36], ""),
                     "side": o["crop"].split("_")[1], "axis": o["axis"], "expected": o["target"],
                     "label": "" if o["label"] is None else o["label"], "label_text": o.get("text") or "",
                     "status": o["status"], "note": o.get("note", ""), "seconds": o.get("secs", ""),
                     "label_as_typed": o.get("label_as_typed", ""), "adjudication": o.get("adjudication", ""),
                     "labeller": "Tuệ, blind page (target hidden)"})
    (out / "crops/dev").mkdir(parents=True, exist_ok=True)
    k = 0
    for s in ("", "b", "c", "d"):
        for o in json.loads((LAB / f"tick-labels-sample60{s}.json").read_text()):
            src = W / "tick-harvest/crops" / o["crop"]
            if not src.exists():
                continue
            f = f"d{k:03d}.png"; k += 1
            shutil.copy2(src, out / "crops/dev" / f)
            note = o.get("note", "")
            rows.append({"set": "dev", "file": f"crops/dev/{f}", "source_crop": o["crop"],
                         "map_id": o["crop"][:36], "sheet": names.get(o["crop"][:36], ""),
                         "side": o["crop"].split("_")[1], "axis": o["axis"], "expected": o["target"],
                         "label": "" if o["label"] is None else o["label"], "label_text": "",
                         "status": "cut" if note.startswith("label cut") else ("none" if o["label"] is None else "label"),
                         "note": note, "seconds": "", "label_as_typed": "", "adjudication": "",
                         "labeller": f"not recorded, sample60{s} (target stored beside the label)"})
    with (out / "labels.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, list(rows[0])); w.writeheader(); w.writerows(rows)

    tess = json.loads((W / "tick-nn3/tess-v2.json").read_text())
    pseudo = json.loads((W / "tick-nn3/pseudo-v21.json").read_text())
    kept = {p["crop"] for p in pseudo if not p["text"].endswith("g")}  # whole-grade pseudo forms were dropped
    mrows = []
    sys.path.insert(0, str(HERE.parent))
    from train_tick_nn import is_val
    from train_tick_nn_v2 import attribute
    for e in tess:
        a = attribute(e)
        if a:
            mrows.append({"crop": rel(e["crop"]), "map_id": e["map_id"], "axis": e["axis"], "expected": e["target"],
                          "text": a[1],
                          "source": "tesseract-attributed", "split": "val" if is_val(e["map_id"]) else "train"})
    for p in pseudo:
        if p["crop"] in kept:
            mrows.append({"crop": rel(p["crop"]), "map_id": p["map_id"], "axis": p["axis"], "expected": p["target"],
                          "text": p["text"], "source": "pseudo-v2 (own confident read)", "split": "train"})
    assert not ({m["map_id"] for m in mrows} & {r["map_id"] for r in rows}), "a test sheet has machine labels"
    with (out / "machine-labels.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, list(mrows[0])); w.writeheader(); w.writerows(mrows)
    if train:
        (out / "crops/train").mkdir(parents=True, exist_ok=True)
        for m in {m["crop"] for m in mrows}:  # crops/train/<harvest>/<name>: the two harvests cut the same tick differently
            d, name = m.split("/")
            (out / "crops/train" / d).mkdir(exist_ok=True)
            shutil.copy2(W / d / "crops" / name, out / "crops/train" / m)

    (out / "reads").mkdir(exist_ok=True)
    for f in ("reads-v2.json", "reads-v21.json", "reads-tess.json"):
        shutil.copy2(W / "tick-blind" / f, out / "reads" / f)
    shutil.copy2(REPO / "docs/research/tick-label-dataset.md", out / "README.md")
    shutil.copy2(REPO / "docs/research/tick-blind-gate.md", out / "GATE.md")

    sums = []
    for p in sorted(out.rglob("*")):
        if p.is_file() and p.name != "SHA256SUMS":
            sums.append(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(out)}")
    (out / "SHA256SUMS").write_text("\n".join(sums) + "\n")
    print(f"{len(rows)} hand-labelled rows, {len(mrows)} machine-labelled rows, {len(sums)} files -> {out}")


if __name__ == "__main__":
    main()
