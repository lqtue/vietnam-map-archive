"""One stage interface (PACKAGE.md step 1).

A stage runs one script under the tracer, which logs every file the script reads (its data and its own code). The cache
entry holds those reads and the outputs, each with its sha256. A later run skips the script when the stage version, every
read file and every output are unchanged; otherwise it reruns. Either way the run record gets the reads as inputs and the
outputs with stage, component and version. Tile requests are logged per stage (tiles.py); a cache hit fetches nothing."""
from __future__ import annotations
import json, subprocess, sys, tempfile
from pathlib import Path
from .record import Run, sha256

CACHE = Path(__file__).resolve().parents[1] / "cache"


def _same(files: dict) -> bool:
    return all(Path(p).exists() and sha256(Path(p)) == h for p, h in files.items())


def script(R: Run, name: str, version: str, path: Path, cwd: Path, outputs: list[Path], roots: list[Path],
           args: list[str] = (), python: str | None = None, env: dict | None = None) -> str:
    """Run `path` as stage `name`. Returns 'hit' or 'ran'."""
    CACHE.mkdir(exist_ok=True)
    entry = CACHE / f"{name}.json"
    c = json.loads(entry.read_text()) if entry.exists() else None
    if c and c["version"] == version and c["script"] == str(path) and c.get("args", []) == list(args) and _same(c["reads"]) and _same(c["outputs"]):
        status = "hit"
    else:
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as t: log = t.name
        from . import tiles
        tlog = CACHE / f"{name}.tiles.tsv"; tlog.unlink(missing_ok=True)
        env = {**__import__("os").environ, "PYTHONPATH": str(Path(__file__).resolve().parents[1]),
               "VMA_TILE_LOG": str(tlog), "VMA_TILE_CACHE": str(tiles.cache_dir()), "VMA_TILES_R2": "1", **(env or {})}
        r = subprocess.run([python or sys.executable, "-m", "vma_place.trace", log, ":".join(map(str, roots)), str(path), *args],
                           cwd=cwd, capture_output=True, text=True, env=env)
        if r.returncode: raise RuntimeError(f"stage {name} failed:\n{r.stderr[-2000:]}")
        outs = {str(o) for o in outputs}
        reads = [p for p in json.loads(Path(log).read_text()) if p not in outs]
        c = {"version": version, "script": str(path), "args": list(args), "reads": {p: sha256(Path(p)) for p in reads},
             "outputs": {str(o): sha256(Path(o)) for o in outputs}, "tiles": tiles.summary(tlog)}
        entry.write_text(json.dumps(c, indent=1))
        status = "ran"
    for p in c["reads"]: R.add_input(Path(p), f"{name}: {p}")
    for o in outputs: R.add_output(Path(o), name, name, version)
    R.m.setdefault("stages", {})[name] = {"version": version, "cache": status, "reads": len(c["reads"]),
                                          "tiles": c.get("tiles", {}) if status == "ran" else {"requests": 0}}
    return status
