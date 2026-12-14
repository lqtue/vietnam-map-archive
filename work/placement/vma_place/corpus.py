"""A corpus: several series on one grid, run in a fixed order with corpus stages between them (CORPUS.md).

Profile: profiles/corpus/<name>.json, a list of steps. A step is either {"series": name} (that series' own pipeline,
run into <root>/<series>/) or {"stage": {...}} (a cached stage whose work spans series, e.g. the twin fit). The corpus
record writes one row per sheet of every series: placement, reason, twin and twin verdict."""
from __future__ import annotations
import importlib, json
from pathlib import Path
from . import series, stage
from .paths import python, resolve
from .record import Run

PROFILES = Path(__file__).resolve().parent / "profiles" / "corpus"

def names():
    return sorted(p.stem for p in PROFILES.glob("*.json"))

def run(name: str, root: Path) -> Run:
    root = Path(root); root.mkdir(parents=True, exist_ok=True)
    prof = json.loads((PROFILES / f"{name}.json").read_text())
    (root / "profile.json").write_text(json.dumps(prof, indent=1, ensure_ascii=False))
    R = Run(root); done = {}
    for step in prof["steps"]:
        if "series" in step:
            sr = root / step["series"]; series.run(step["series"], sr); done[step["series"]] = sr
            from .paths import W                      # a fixed copy for later corpus stages (same bytes, so their cache holds)
            ex = W / f"corpus-{step['series']}-routing.json"; new = (sr / "routing.json").read_bytes()
            if not ex.exists() or ex.read_bytes() != new: ex.write_bytes(new)
            R.add_input(sr / "routing.json", f"series run {step['series']}")
        else:
            e = step["stage"]
            stage.script(R, e["name"], e["version"], Path(resolve(e["script"])), Path(resolve(e["cwd"])),
                         [Path(resolve(o)) for o in e["outputs"]], [Path(resolve(r)) for r in e["roots"]],
                         [resolve(a) for a in e["args"]], python=python(e["python"]),
                         env={k: resolve(v) for k, v in e["env"].items()} or None)
    mod, fn = prof["record"].split(":")
    getattr(importlib.import_module(mod), fn)(R, root, done)
    R.save()
    return R

def sheets(R: Run, root: Path, runs: dict):
    """corpus-sheets.json: every sheet of both editions with its outcome and its twin."""
    from .paths import W
    from . import route_325 as RT
    rows = []
    r2 = json.loads((runs["indochine-100k-2nd"] / "routing.json").read_text())
    r1 = json.loads((runs["indochine-100k-1st"] / "routing.json").read_text())
    L = json.loads((W / "twins-325-561.json").read_text())
    S1 = {v["name"]: v for v in RT.sheets().values()}
    for ed, r in (("2nd", r2), ("1st", r1)):
        for n, v in r["placed"].items():
            rows.append(dict(edition=ed, name=n, sheet=v.get("sheet"), outcome="placed", how=v.get("how")))
        for n, v in r["to_person"].items():
            rows.append(dict(edition=ed, name=n, sheet=v.get("sheet"), outcome="to a person", stage=v.get("stage"),
                             signals=v.get("signals")))
    for row in rows:
        if row["edition"] == "1st":
            l = L.get(row["name"], {}); row["sheet"] = row["sheet"] or (S1.get(row["name"]) or {}).get("sheet") or l.get("sheet")
            row["twin"] = l.get("twins", [[None, None]])[0][1] if l.get("twins") else None
            row["twin_kind"] = l.get("kind"); row["twin_name_agrees"] = l.get("name_agrees")
            s = S1.get(row["name"])
            row["twin_verdict"] = RT.twin_verdict(s) if s else None
    from . import triage
    tc = triage.cards(runs); chk = triage.check(tc, runs)
    (root / "triage-cards.json").write_text(json.dumps(tc, indent=1, ensure_ascii=False))
    (root / "triage-check.json").write_text(json.dumps(chk, indent=1, ensure_ascii=False))
    R.add_output(root / "triage-cards.json", "corpus", "triage", triage.VERSION)
    R.m["triage"] = {k: chk[k] for k in ("version", "cards", "reproduces")} | {"mismatches": len(chk["mismatches"])}
    out = root / "corpus-sheets.json"
    out.write_text(json.dumps(rows, indent=1, ensure_ascii=False))
    R.add_output(out, "corpus", "corpus-sheets", "1")
    from collections import Counter
    R.m["corpus"] = {ed: dict(Counter((x["outcome"] if x["outcome"] != "placed" else f"placed: {x['how']}") for x in rows if x["edition"] == ed))
                     for ed in ("2nd", "1st")}
