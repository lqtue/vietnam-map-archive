"""One runner for every series (UNIFY.md). The profile lists the inputs and the stages; the stage order is fixed here.

A profile can leave a stage out; it cannot reorder them. After the last stage, the series' decision function
(`route` in the profile, "module:function") writes routing.json and whatever else the series records."""
from __future__ import annotations
import importlib
from pathlib import Path
from . import stage
from .paths import python, resolve
from .record import Run

ORDER = ["scout", "corners", "witnesses", "cell", "typed", "route", "place", "warnings"]    # inputs come before all of them


def run(root: Path, profile: dict) -> Run:
    """Run the profile's stages in order (each cached), then its decision function. Nothing is fetched here."""
    R = Run(root)
    for i in profile["inputs"]:
        R.add_input(Path(resolve(i["path"].format(**profile))), i["role"].format(**profile))
    last = -1
    for e in profile["stages"]:
        k = ORDER.index(e["stage"])
        if k < last: raise ValueError(f"stage {e['name']} ({e['stage']}) is out of order; the order is {ORDER}")
        last = k
        stage.script(R, e["name"], e["version"], Path(resolve(e["script"])), Path(resolve(e["cwd"])),
                     [Path(resolve(o)) for o in e["outputs"]], [Path(resolve(r)) for r in e["roots"]],
                     [resolve(a) for a in e["args"]], python=python(e["python"]),
                     env={k: resolve(v) for k, v in e["env"].items()} or None)
    mod, fn = profile["route"].split(":")
    getattr(importlib.import_module(mod), fn)(R, Path(root), profile)
    R.save()
    return R
