#!/usr/bin/env python3
"""Fresh-sheet test, whole-edge finder vs centre-corner finder (rule: docs/research/l7014-edge-fresh.md). Run from the worktree root.
  python3 -I scripts/l7014_gates/edge_fresh.py draw        # unused population, seeded sample 50 + 10 reserve -> work/l7014-gates/edge-fresh/draw.json (once)
  python3 -I scripts/l7014_gates/edge_fresh.py download    # the 50 (and reserve, only on a failure), 1 request/s, browser UA, no personal data
  python3 -I scripts/l7014_gates/edge_fresh.py run         # both FROZEN finders, raster only -> finder-edge.json, finder-centre.json (in edge-fresh/)
Data (PDFs, outputs) stay in git-ignored work/l7014-gates/edge-fresh/."""
import hashlib, json, random, sys, time, urllib.request
from pathlib import Path
sys.path.insert(0, "scripts/l7014"); sys.path.insert(0, "scripts/l7014_gates")
W = Path("work/l7014-gates"); E = W / "edge-fresh"; PDF = E / "pdf"
FROZEN_SHA = "11ea2223a145834761a3132a0a4c54a67ae0368d30baeb7691d0d7c2975baef3"
FINDER = Path("scripts/l7014/l7014_neatline.py")
SEED_OLD, SEED = 20261212, 20261222
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
K = ("NW", "NE", "SE", "SW")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def draw():
    from draw import population
    if (E / "draw.json").exists():
        sys.exit("draw.json exists; the draw is made once")
    pop = population()
    used = [x["sheet"] for x in random.Random(SEED_OLD).sample(pop, 80)][:68]
    d_old = json.loads((W / "draw.json").read_text())
    assert used[:50] == d_old["sample"] and used[50:60] == d_old["reserve"], "earlier draw differs"
    fin = json.loads((W / "final.json").read_text())["final"]
    assert all(s in used for s in fin), "a used sheet is outside the first 68"
    unused = sorted(x["sheet"] for x in pop if x["sheet"] not in set(used))
    pick = random.Random(SEED).sample(unused, 60)
    rec = {"seed": SEED, "population": len(pop), "used_excluded": len(used), "unused": len(unused),
           "unused_codes_sha256": hashlib.sha256("\n".join(unused).encode()).hexdigest(),
           "catalogue_sha256": sha(W / "catalogue.json"), "finder_sha256": sha(FINDER), "sample": pick[:50], "reserve": pick[50:]}
    assert rec["finder_sha256"] == FROZEN_SHA, "finder file differs from the frozen one"
    (E / "draw.json").write_text(json.dumps(rec, indent=1))
    print(json.dumps({k: v for k, v in rec.items() if k not in ("sample", "reserve")}, indent=1)); print("sample", rec["sample"]); print("reserve", rec["reserve"])


def fetch(s, cat):
    f = PDF / f"{s}.pdf"
    if f.exists() and f.stat().st_size > 100000:
        return True
    time.sleep(1.0)
    try:
        with urllib.request.urlopen(urllib.request.Request(cat[s]["pdf"], headers={"User-Agent": UA}), timeout=180) as r:
            f.write_bytes(r.read())
        print(s, f.stat().st_size, flush=True)
        return True
    except Exception as e:
        print(s, "ERROR", e, flush=True); return False


def openable(s):
    from osgeo import gdal
    gdal.UseExceptions()
    try:
        ds = gdal.OpenEx(str(PDF / f"{s}.pdf"), open_options=["DPI=300"])
        return ds.RasterXSize >= 3000
    except Exception:
        return False


def download():
    PDF.mkdir(parents=True, exist_ok=True)
    cat = {x["sheet"]: x for x in json.loads((W / "catalogue.json").read_text())["sheets"]}
    d = json.loads((E / "draw.json").read_text())
    final, replaced, res = [], [], list(d["reserve"])
    for s in d["sample"]:
        if fetch(s, cat) and openable(s):
            final.append(s)
        else:
            replaced.append(s)
            while res:
                r = res.pop(0)
                if fetch(r, cat) and openable(r):
                    final.append(r); break
    assert len(final) == 50, len(final)
    (E / "final.json").write_text(json.dumps({"final": final, "replaced": replaced}, indent=1))
    print(len(final), "sheets; replaced", replaced)


def run():
    import l7014_neatline as N
    assert sha(FINDER) == FROZEN_SHA, "finder file differs from the frozen one"
    final = json.loads((E / "final.json").read_text())["final"]
    edge, cen = {}, {}
    for s in final:
        t0 = time.time(); p = PDF / f"{s}.pdf"
        try:
            edge[s] = N.frame_edges(p)
        except Exception as e:
            edge[s] = {"ok": False, "why": [f"error: {e}"], "corners": {}}
        try:
            r = N.corners(p, centre=True)
            if r is None:
                cen[s] = {"result": None}
            else:
                c, lines, Wd, Ht, (good, why) = r
                cen[s] = {"result": "ok", "corners": c, "lines": lines, "W": Wd, "H": Ht, "quad_ok": good, "why": why}
        except Exception as e:
            cen[s] = {"result": None, "error": str(e)}
        print(s, "edge", edge[s]["ok"], "| centre", cen[s]["result"], [cen[s]["corners"][k]["ok"] and all(cen[s]["corners"][k]["centred"].values()) for k in K] if cen[s]["result"] else "", round(time.time() - t0, 1), flush=True)
    (E / "finder-edge.json").write_text(json.dumps(edge, indent=1)); (E / "finder-centre.json").write_text(json.dumps(cen, indent=1))
    print("whole-edge answered", sum(e["ok"] for e in edge.values()), "of", len(edge))


if __name__ == "__main__":
    {"draw": draw, "download": download, "run": run}[sys.argv[1]]()
