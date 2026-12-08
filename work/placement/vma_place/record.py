"""The run record: what went in, what came out, which gates passed. `verify` reruns every scorer and compares.

A gate is registered with the scorer that produced its numbers (module:function and its keyword arguments). verify
imports and calls it again and fails on any difference: the paper quotes only numbers verify reproduces."""
from __future__ import annotations
import datetime, hashlib, importlib, json, subprocess
from pathlib import Path


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def code_commit() -> str:
    try:
        sha = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=Path(__file__).parent).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain", "--", "."], capture_output=True, text=True,
                               cwd=Path(__file__).parent).stdout.strip()
        return sha + ("+dirty" if dirty else "")
    except OSError:
        return "unknown"


class Run:
    def __init__(self, root: Path):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self.path = self.root / "manifest.json"
        self.m = json.loads(self.path.read_text()) if self.path.exists() else {
            "created": datetime.datetime.now().isoformat(timespec="seconds"), "inputs": {}, "outputs": {}, "gates": {}}

    def save(self):
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.m, indent=1, ensure_ascii=False))
        tmp.replace(self.path)

    def add_input(self, path: Path, role: str):
        self.m["inputs"][role] = {"path": str(path), "sha256": sha256(Path(path))}

    def add_output(self, path: Path, stage: str, component: str, version: str):
        self.m["outputs"][str(path)] = {"stage": stage, "component": component, "version": version,
                                        "sha256": sha256(Path(path))}

    def gate(self, name: str, rule: Path, scorer: str, kwargs: dict, result: dict, component: str, version: str):
        """result must hold 'verdict' ('pass' / 'fail' / other) and the numbers the verdict rests on."""
        self.m["gates"][name] = {"rule": str(rule), "rule_sha256": sha256(Path(rule)), "scorer": scorer, "kwargs": kwargs,
                                 "result": result, "component": component, "version": version, "code": code_commit(),
                                 "at": datetime.datetime.now().isoformat(timespec="seconds")}


def call(scorer: str, kwargs: dict) -> dict:
    mod, fn = scorer.split(":")
    return getattr(importlib.import_module(mod), fn)(**kwargs)


def verify(run_root: Path) -> list[str]:
    """Every input unchanged, every rule unchanged, every gate's numbers reproduced. Returns the problems (empty = ok)."""
    r = Run(run_root)
    bad = []
    for role, v in r.m["inputs"].items():
        p = Path(v["path"])
        if not p.exists() or sha256(p) != v["sha256"]:
            bad.append(f"input changed or missing: {role} {p}")
    for name, g in r.m["gates"].items():
        if sha256(Path(g["rule"])) != g["rule_sha256"]:
            bad.append(f"rule changed after the gate ran: {name}")
        again = call(g["scorer"], g["kwargs"])
        if json.dumps(again, sort_keys=True) != json.dumps(g["result"], sort_keys=True):
            bad.append(f"gate not reproduced: {name}")
    return bad
