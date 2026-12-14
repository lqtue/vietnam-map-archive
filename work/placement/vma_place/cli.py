"""vma-place command line. See ../DESIGN.md.

    vma-place gate join-score --run runs/indochine-100k/2026-12-08 --data <dir with join-325 ... join7-325>
    vma-place verify runs/indochine-100k/2026-12-08
    vma-place check-publish --run <run> --package <files...> --needs <gate...> --rollback <snapshot.json>"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
from . import record, writer

HERE = Path(__file__).resolve().parent
GATES = {
    "join-score": dict(rule=HERE.parent / "gates/join-score.md", scorer="vma_place.joins:gate",
                       component="join-score", version_from="vma_place.joins"),
    "route-325": dict(rule=HERE.parent / "PLAN-325.md", scorer="vma_place.route_325:gate",
                      component="route-325", version_from="vma_place.route_325"),
    "route-561": dict(rule=HERE.parent / "gates/route-561.md", scorer="vma_place.route_561:gate",
                      component="route-561", version_from="vma_place.route_561"),
}


def main(argv=None):
    ap = argparse.ArgumentParser(prog="vma-place")
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("gate"); g.add_argument("name", choices=GATES); g.add_argument("--run", required=True)
    g.add_argument("--data", default="")
    v = sub.add_parser("verify"); v.add_argument("run", nargs="?"); v.add_argument("--all", action="store_true")
    v.add_argument("--series", nargs="*")
    p = sub.add_parser("run-561"); p.add_argument("run")
    r = sub.add_parser("run"); g2 = r.add_mutually_exclusive_group(required=True); g2.add_argument("--series"); g2.add_argument("--corpus"); r.add_argument("run")
    sub.add_parser("series")
    wr = sub.add_parser("write"); wr.add_argument("run"); wr.add_argument("--published", required=True)
    c = sub.add_parser("check-publish"); c.add_argument("--run", required=True); c.add_argument("--package", nargs="*", default=[])
    c.add_argument("--needs", nargs="*", default=[]); c.add_argument("--rollback")
    a = ap.parse_args(argv)

    if a.cmd == "gate":
        spec = GATES[a.name]
        import importlib
        version = importlib.import_module(spec["version_from"]).VERSION
        kwargs = ({"routing": str(Path(a.run).resolve() / "routing.json"), "rerun": str(Path(a.data).resolve())}
                  if a.name == "route-561" else {"routing": str(Path(a.run).resolve() / "routing.json")}
                  if a.name == "route-325" else {"data": str(Path(a.data).resolve())})
        res = record.call(spec["scorer"], kwargs)
        run = record.Run(Path(a.run))
        run.gate(a.name, spec["rule"], spec["scorer"], kwargs, res, spec["component"], version)
        run.save()
        print(json.dumps({k: v for k, v in res.items() if k not in ("n_pairs", "s_pairs")}, ensure_ascii=False))
        return 0 if res["verdict"] == "pass" else 1
    if a.cmd == "series":
        from . import series
        for n in series.names(): print(n, "|", series.load(n)["status"])
        return 0
    if a.cmd == "run":
        if a.corpus:
            from . import corpus
            corpus.run(a.corpus, Path(a.run)); print("ran corpus", a.corpus, "->", a.run); return 0
        from . import series
        series.run(a.series, Path(a.run)); print("ran", a.series, "->", a.run); return 0
    if a.cmd == "run-561":
        from . import series                      # alias for: run --series indochine-100k-2nd
        series.run("indochine-100k-2nd", Path(a.run)); print("ran; routing.json written"); return 0
    if a.cmd == "verify" and a.all:
        from . import check_all
        return check_all.main(a.series)
    if a.cmd == "verify":
        bad = record.verify(Path(a.run))
        print("verified: every gate reproduced" if not bad else "\n".join(bad))
        return 0 if not bad else 1
    if a.cmd == "write":
        print(json.dumps(writer.write_files(Path(a.run), Path(a.published)))); return 0
    if a.cmd == "check-publish":
        why = writer.check(record.Run(Path(a.run)), [Path(p) for p in a.package], a.needs,
                           Path(a.rollback) if a.rollback else None)
        print("may publish (still needs the person's yes)" if not why else "refused:\n- " + "\n- ".join(why))
        return 0 if not why else 1


if __name__ == "__main__":
    sys.exit(main())
