"""`vma-place verify --all` (PACKAGE.md step 7): for every series in references.json, rerun it into a scratch folder,
compare its routing and warnings with the reference run byte for byte, rerun its gate, and verify the reference run's
record. A difference is reported, never fixed here: a changed stage is a new version with its own test."""
from __future__ import annotations
import json, tempfile
from pathlib import Path
from . import record, series
from .cli import GATES

HERE = Path(__file__).resolve().parent
BASE = HERE.parent


def check(name: str, ref: dict) -> dict:
    refdir = BASE / ref["reference"]
    out = {"reference": ref["reference"], "problems": []}
    out["problems"] += [f"reference: {p}" for p in record.verify(refdir)]
    with tempfile.TemporaryDirectory(prefix=f"check-{name}-") as tmp:
        series.run(name, Path(tmp))
        for f in ("routing.json", "warnings.json"):
            a, b = refdir / f, Path(tmp) / f
            if a.exists() != b.exists() or (a.exists() and a.read_bytes() != b.read_bytes()):
                out["problems"].append(f"{f} differs from the reference")
        spec = GATES[ref["gate"]]
        kw = {"routing": str(Path(tmp) / "routing.json"), **{k: str((BASE / v).resolve()) for k, v in ref["gate_kwargs"].items()}}
        res = record.call(spec["scorer"], kw)
        out["verdict"] = res["verdict"]
        g = json.loads((refdir / "manifest.json").read_text())["gates"].get(ref["gate"])
        if g and json.dumps(g["result"], sort_keys=True) != json.dumps(res, sort_keys=True):
            out["problems"].append("gate result differs from the reference run's")
    return out


CORPORA = {"indochine-100k": "runs/indochine-100k/2026-12-14-corpus-c"}


def check_corpus(name: str, ref: str) -> list[str]:
    """Rerun the corpus into a scratch folder; every series routing and the corpus record must match byte for byte."""
    from . import corpus
    refdir = BASE / ref; problems = []
    with tempfile.TemporaryDirectory(prefix=f"corpus-{name}-") as tmp:
        corpus.run(name, Path(tmp))
        files = ["corpus-sheets.json"] + [f"{d.name}/routing.json" for d in refdir.iterdir() if (d / "routing.json").exists()]
        for f in files:
            if (refdir / f).read_bytes() != (Path(tmp) / f).read_bytes(): problems.append(f"{f} differs from the reference")
    return problems


def main(only: list[str] | None = None) -> int:
    refs = json.loads((HERE / "references.json").read_text())
    bad = 0
    for name, ref in refs.items():
        if only and name not in only: continue
        r = check(name, ref); bad += bool(r["problems"])
        print(name, "|", r.get("verdict"), "|", "ok" if not r["problems"] else "; ".join(r["problems"]))
    for name, ref in CORPORA.items():
        if only and name not in only: continue
        p = check_corpus(name, ref); bad += bool(p)
        print("corpus", name, "|", "ok" if not p else "; ".join(p))
    return 1 if bad else 0
