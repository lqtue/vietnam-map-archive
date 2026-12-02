"""Pack the tick-label dataset: hand labels, their crops, machine labels, reader outputs, checksums.

python3 build_tick_dataset.py <main checkout> <out dir> [--train-crops]

Writes to <out dir> (outside the repo; nothing is published by this script):
  crops/gate1, gate2, gate3/  the 300 blind crops of each gate (tick-harvest-all pixels), gate1-000.png ...
  crops/s325/      the 300 blind crops of the series-325 draw (tick-325-blind pixels), s325-000.png ...
  crops/s325b/     the 300 blind crops of series-325 gate B (tick-325b pixels), s325b-000.png ...
  crops/dev/       the earlier hand-labelled crops (tick-harvest pixels), d000.png ...
  labels.csv       one row per hand-labelled crop (five blind sets and the dev set: 1,500 + 240 rows)
  machine-labels.csv  training crops labelled by Tesseract attribution or by v2's own reads
  crops/train/     those training crops, only with --train-crops (about 1 GB)
  reads/<set>/     the readers' raw outputs on each blind set (scored once)
  README.md, GATE*.md, whole-bare-recount.tsv, whole-bare-check-blind.json  the datasheet, the five gate write-ups, the by-eye recount (docs/research/tick-label-dataset.md)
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


# set -> (typed labels, checked labels, crop folder, reads folder, extra on how)
SETS = {
    "gate1": ("tick-labels-blind300.json", "tick-labels-blind300-adjudicated.json", "tick-harvest-all", "tick-blind", ""),
    "gate2": ("tick-labels-blind300-2.json", "tick-labels-blind300-2-checked.json", "tick-harvest-all", "tick-blind-2", ""),
    "gate3": ("tick-labels-blind300-3.json", "tick-labels-blind300-3-checked.json", "tick-harvest-all", "tick-blind-3", ""),
    "s325": ("tick-labels-325-blind300.json", "tick-labels-325-blind300-checked.json", "tick-325-blind", "tick-325-blind", ""),
    "s325b": ("tick-labels-325b-blind300.json", "tick-labels-325b-checked.json", "tick-325b", "tick-325b", ""),
}
name_key = {"gate1": "g1", "gate2": "g2", "gate3": "g3", "s325": "", "s325b": ""}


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
    eye = {(r["set"], int(r["crop_i"])): r["printed_by_eye"]
           for r in csv.DictReader((LAB / "whole-bare-recount.tsv").open(), delimiter="\t")}
    for name, (raw_f, chk_f, crop_dir, read_dir, how) in SETS.items():
        raw = {o["i"]: o for o in json.loads((LAB / raw_f).read_text())}
        (out / "crops" / name).mkdir(parents=True, exist_ok=True)
        for o in json.loads((LAB / chk_f).read_text()):
            f = f"{name}-{o['i']:03d}.png"
            shutil.copy2(W / crop_dir / "crops" / o["crop"], out / "crops" / name / f)
            r = raw[o["i"]]
            map_id = o.get("sheet") or o["crop"][:36]
            typed = r.get("text") or r.get("status") or ""
            changed = (r.get("status"), r.get("text")) != (o.get("status"), o.get("text"))
            rows.append({"set": name, "file": f"crops/{name}/{f}", "source_crop": o["crop"],
                         "map_id": map_id, "sheet": names.get(map_id, ""),
                         "side": o.get("side") or o["crop"].split("_")[1], "axis": o["axis"], "expected": o["target"],
                         "label": "" if o["label"] is None else o["label"], "label_text": o.get("text") or "",
                         "status": o["status"], "note": o.get("note", ""), "seconds": o.get("secs", ""),
                         "label_as_typed": (r.get("text") or r.get("status")) if changed else "",
                         "adjudication": o.get("adjudication") or o.get("check") or "",
                         "printed_by_eye_if_noted_whole": eye.get((name_key[name], o["i"]), ""),
                         "stage_325": ("1 (scored)" if o["i"] < 213 else "2 (labelled, not scored)") if name == "s325" else "",
                         "labeller": "Tuệ, blind page (target hidden)" + how})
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
                         "printed_by_eye_if_noted_whole": "", "stage_325": "",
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
    for name, (_, _, _, read_dir, _) in SETS.items():
        (out / "reads" / name).mkdir(exist_ok=True)
        pats = ("reads.json", "boxes.json", "score.json") if name == "s325b" else ("reads-*.json",)
        for pat in pats:
            for f in sorted((W / read_dir).glob(pat)):
                shutil.copy2(f, out / "reads" / name / f.name)
    shutil.copy2(REPO / "docs/research/tick-label-dataset.md", out / "README.md")
    shutil.copy2(LAB / "whole-bare-recount.tsv", out / "whole-bare-recount.tsv")
    shutil.copy2(LAB / "whole-bare-check-blind.json", out / "whole-bare-check-blind.json")
    for g, d in (("", "tick-blind-gate"), ("-2", "tick-blind-gate-2"), ("-3", "tick-blind-gate-3"), ("-325", "tick-blind-gate-325"),
                 ("-325b", "tick-blind-gate-325b")):
        shutil.copy2(REPO / f"docs/research/{d}.md", out / f"GATE{g}.md")

    sums = []
    for p in sorted(out.rglob("*")):
        if p.is_file() and p.name != "SHA256SUMS":
            sums.append(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(out)}")
    (out / "SHA256SUMS").write_text("\n".join(sums) + "\n")
    print(f"{len(rows)} hand-labelled rows, {len(mrows)} machine-labelled rows, {len(sums)} files -> {out}")


if __name__ == "__main__":
    main()
