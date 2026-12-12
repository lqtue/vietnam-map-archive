"""Run a script and log every file it reads (data and code) under the given roots. Used by stage.py.

    python -m vma_place.trace <log.json> <root1:root2> <script.py> [args...]"""
import json, os, runpy, sys

def main():
    log, roots, script, *args = sys.argv[1:]
    roots = [os.path.realpath(r) for r in roots.split(":")]
    reads = set()

    def hook(ev, a):
        if ev != "open" or not a or not isinstance(a[0], (str, bytes, os.PathLike)): return
        mode = a[1] if len(a) > 1 and isinstance(a[1], str) else "r"
        if any(c in mode for c in "wax+"): return
        try: p = os.path.realpath(os.fsdecode(a[0]))
        except (TypeError, ValueError): return
        if any(p.startswith(r + os.sep) for r in roots) and os.path.isfile(p): reads.add(p)

    sys.addaudithook(hook)
    sys.argv = [script, *args]
    sys.path.insert(0, os.path.dirname(os.path.abspath(script)))
    try:
        runpy.run_path(script, run_name="__main__")
    finally:
        with open(log, "w") as f: json.dump(sorted(reads), f, indent=1)

if __name__ == "__main__":
    main()
