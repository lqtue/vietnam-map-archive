"""Odd 1st-edition sheets: fetch the four corner crops and build the typing set (rule: docs/research/type-odd-325.md).
    VMA_TILES_R2=1 python3 km_type_odd_325.py fetch
    python3 km_type_odd_325.py serve [port]      (the km_type_325 page on this set)
    python3 km_type_odd_325.py score"""
import json, os, random, socket, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]; W = REPO / "work/indochine-100k"; O = W / "km-type-odd-325"
sys.path.insert(0, str(REPO / "work/placement")); sys.path.insert(0, str(Path(__file__).parent))
RUN = REPO / "work/placement/runs/indochine-100k/2026-12-13-stage-1st-v9/routing.json"
BOX = {"NW": (-280, -180, 800, 260), "NE": (-520, -180, 800, 280), "SW": (-300, -100, 840, 300), "SE": (-540, -100, 840, 300)}

def sheets():
    R = json.loads(RUN.read_text())
    return sorted(n for n, v in R["to_person"].items() if any(x in ("S15 cell not read", "S15 odd frame (off-lattice km)") for x in v) and n != "Ron (W)")

def fetch():
    assert os.environ.get("VMA_TILES_R2") == "1"
    _g = socket.getaddrinfo
    def _v4(*a, **k):
        k["family"] = socket.AF_INET
        if len(a) > 2: a = a[:2] + a[3:]
        return _g(*a, **k)
    socket.getaddrinfo = _v4
    sys.path.insert(0, str(REPO / "work/core")); from vma_core import iiif as I
    real, n = I._vma_get, [0]
    def only(url, *a, **k):
        assert url.startswith("https://tiles.maparchive.vn/"), url; n[0] += 1; return real(url, *a, **k)
    I._vma_get = only
    from vma_place import route_325 as RT
    S = {s["name"]: (sid, s) for sid, s in RT.sheets().items()}
    A = {(a["sid"], a["c"]): a for a in json.loads((W / "corner-audit-325/model-v2/corners-all.json").read_text())}
    L = json.loads((W / "first-325/live-after-write-2026-12-07.json").read_text()); base = {s["id"]: s["iiif_image"] for s in L["first"]}
    (O / "src").mkdir(parents=True, exist_ok=True); (O / ".gitignore").write_text("*\n!rule-inputs.json\n")
    meta = {}
    for name in sheets():
        sid, s = S[name]; info = I.get_image_info(base[sid]); Wd, H = info["width"], info["height"]
        meta[name] = {"sheet": sid, "rect_km": {c: [v / 1000 for v in s["rect"][c]] for c in s["rect"]}}
        for c in ("NW", "NE", "SW", "SE"):
            a = A.get((sid, c), {}); xy = a.get("new") if a.get("ok") else a.get("live")
            if not xy: continue
            out = O / "src" / f"{sid}.{c}.jpg"
            if out.exists(): continue
            x, y = xy; dx, dy, w, h = BOX[c]
            X0, Y0 = max(0, int(x + dx)), max(0, int(y + dy)); X1, Y1 = min(Wd, int(x + dx + w)), min(H, int(y + dy + h))
            I.fetch_crop_level0(base[sid], X0, Y0, X1 - X0, Y1 - Y0, (X1 - X0) // 2).convert("RGB").save(out, quality=92)
    (O / "rule-inputs.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False))
    # the typing set: odd-sheet corners + 8 fillers from sheets the reader fixed
    C = json.loads((W / "cells-325.json").read_text()); R = json.loads(RUN.read_text())
    items = [dict(name=n, corner=f.name.split(".")[1], kind="sample", src=str(f)) for n, m in meta.items()
             for f in sorted((O / "src").glob(f"{m['sheet']}.*.jpg"))]
    rng = random.Random(20261213 + 1); fixed = sorted(n for n in R["placed"] if n in C and C[n]["verdict"] == "fixed")
    for n in rng.sample(fixed, 8):
        sid = C[n]["sheet"]; k = rng.choice(["NW", "SW"] if "(W)" in n else ["NE", "SE"])
        for p in (W / "km-cells-325/crops" / f"{sid}.{k}.jpg", W / "km-cells-325/bottom/crops" / f"{sid}.{k}.jpg"):
            if p.exists(): items.append(dict(name=n, corner=k, kind="filler", expect=C[n]["expect"][k], src=str(p))); break
    rng.shuffle(items); (O / "crops").mkdir(exist_ok=True)
    from PIL import Image
    for i, it in enumerate(items):
        it["i"] = i; it["file"] = f"c{i:03d}.jpg"; Image.open(it["src"]).convert("RGB").save(O / "crops" / it["file"], quality=92)
    (O / "key.json").write_text(json.dumps(items, indent=1, ensure_ascii=False))
    (O / "answers.json").write_text(json.dumps([dict(i=it["i"]) for it in items]))
    print("sheets", len(meta), "crops", len(items))

if __name__ == "__main__" and sys.argv[1] != "score":
    c = sys.argv[1]
    if c == "fetch": fetch()
    elif c == "serve":
        import km_type_325 as T; T.OUT = O; sys.argv = ["x", "serve"] + sys.argv[2:]; T.serve()

def score():
    key = json.loads((O / "key.json").read_text()); ans = {a["i"]: a for a in json.loads((O / "answers.json").read_text())}
    meta = json.loads((O / "rule-inputs.json").read_text())
    def two(a): return a.get("vals") if a.get("status") == "typed" and a.get("vals") and len(a["vals"]) == 2 else None
    def close(p, q): return abs(p - q) <= 0.5
    def agrees(v, x, y):
        a, b = v; X, Y = abs(x), abs(y)
        plain = (close(a, X) and close(b, Y)) or (close(a, Y) and close(b, X))
        fo = any(close(abs(h - 1000), Y) and close(abs(w - 700), X) for h, w in ((a, b), (b, a)))
        return plain or fo
    fbad = []; per = {}
    for k in key:
        v = two(ans.get(k["i"], {}))
        if k["kind"] == "filler":
            if v is not None and sorted(map(abs, v)) != sorted(map(abs, k["expect"])): fbad.append((k["name"], k["corner"], v, k["expect"]))
            continue
        x, y = meta[k["name"]]["rect_km"][k["corner"]]
        per.setdefault(k["name"], []).append((k["corner"], v, ans.get(k["i"], {}).get("status"), [round(x, 1), round(y, 1)],
                                              None if v is None else agrees(v, x, y)))
    res = {}
    for n, cs in sorted(per.items()):
        t = [c for c in cs if c[1] is not None]; corners = {c[0] for c in t}
        cover = {"NW", "NE"} <= corners or {"SW", "SE"} <= corners or {"NW", "SW"} <= corners or {"NE", "SE"} <= corners
        if len(t) < 2: res[n] = "not read"
        elif not all(c[4] for c in t): res[n] = "contradicts"
        elif not cover: res[n] = "not read"
        else: res[n] = "fixed by typing"
        print(f"{res[n]:16s} {n:22s}", [(c[0], c[1] or c[2], c[3], c[4]) for c in sorted(cs)])
    from collections import Counter
    out = dict(fillers_bad=fbad, sheets=res); (O / "score.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(Counter(res.values()), "filler mismatches", fbad)

if __name__ == "__main__" and sys.argv[1] == "score": score()
