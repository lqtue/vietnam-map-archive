#!/usr/bin/env python3
"""Planted-fault + contradiction check of a reader version (v8, v9, v10) on the typed sets (signed values) and on the run's
196 sheets (4 corners), exhaustive 12 shifts per sheet. Rule: docs/research/km-reader-local-325.md.
    km_plant9_325.py <version: 6|8|9|10>     -> work/indochine-100k/km-plant9-v<version>-325.json (run once per version)"""
import json, sys
from collections import Counter
from pathlib import Path
HERE = Path(__file__).parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[1] / "work/placement"))
import importlib
import km_reader3_325 as V3
W = HERE.parents[1] / "work/indochine-100k"
SHIFTS = [(a, k) for a in (0, 1) for k in (-2, -1, 1, 2)] + [("d", (sx, sy)) for sx in (-1, 1) for sy in (-1, 1)]
STEP = (37.5, 50.0)

def sets():      # as km_plant4_325.sets (not imported: that module runs its check on import)
    C = json.loads((W / "km-reader-325-ocr-server.json").read_text()); d, T = V3.crops()
    yield "development", [(c["id"], C[c["file"]], c["expect"]) for c in d]
    yield "v1 test", [(t["id"], C[t["file"]], t["expect"]) for t in T if t["kind"] == "sample" and t["file"] in C]
    for b, name in (("2", "v2 test"), ("3", "v3 test"), ("4", "GPU test (GPU texts)")):
        o = json.loads((W / f"km-read-blind{b}-325/ocr.json").read_text()); k = json.loads((W / f"km-read-blind{b}-325/key.json").read_text())
        yield name, [(x["id"], o[x["file"]], x["expect"]) for x in k if x["kind"] == "sample" and x["file"] in o]

def shifted(e, s):
    e = list(e); a, k = s
    if a == "d": e[0] += k[0] * STEP[0]; e[1] += k[1] * STEP[1]
    else: e[a] += k * STEP[a]
    return e
from vma_place import route_325 as M
SKIP = {"Phu - Diên (W)", "Phu - Diên (E)", "Vang - Vieng (W)", "Vang - Vieng (E)", "Xieng - Khouang (W)", "Xieng - Thouang (E)", "Kralanh (E)",
        "Cao - Bang (W)", "Cao - Bang (E)", "Cao -Bang (E)",
        "Kralanh (W)", "Pnom Koulen (E)"}   # amended 12 Dec after results (Tuệ: "ok"); Cao -Bang (E) = spelling fix
REC = M.sheets()
KC = W / "km-cells-325"

def signed(sid, e):
    s = REC.get(sid)
    if not s or s["record_nw"] is None: return None
    x0, y = s["record_nw"]; xs = [x0, x0 + s["record_wkm"]]
    x = [v for v in xs if abs(abs(v) - abs(e[0])) < 1e-6]
    return [x[0], y] if len(x) == 1 and abs(abs(y) - abs(e[1])) < 1e-6 else None

def texts_all():
    """sid.corner -> OCR text, top (GPU) and bottom (GPU)."""
    g = json.loads((KC / "gpu/texts-gpu.json").read_text()); out = {k[2:-4]: v for k, v in g.items() if k.startswith("c_")}
    b = KC / "bottom/texts-gpu.json"
    if b.exists(): out.update({k[2:-4]: v for k, v in json.loads(b.read_text()).items() if k.startswith("c_")})
    return out

def typed_values():
    """(set name, sid, sorted abs expect) -> typed vals, after the third looks (settled slips dropped)."""
    out = {}
    for b, name in (("", "v1 test"), ("2", "v2 test"), ("3", "v3 test"), ("4", "GPU test (GPU texts)")):
        d = W / f"km-read-blind{b}-325"; key = json.loads((d / "key.json").read_text()); ans = {a["i"]: a for a in json.loads((d / "answers.json").read_text())}
        third = {}
        tl = d / "third-look"
        if tl.exists():
            tk = json.loads((tl / "key.json").read_text()); ta = {a["i"]: a for a in json.loads((tl / "answers.json").read_text())}
            third = {k["src"]: ta[k["i"]] for k in tk if "src" in k}
        for k in key:
            if k["kind"] != "sample": continue
            a = third.get(k["file"], ans.get(k["i"], {}))
            if "Kompong" in k["name"] and "Cham (E)" in k["name"] and b == "": a = {}        # first test: print settled by Tuệ's third look = reader's 550
            if a.get("status") == "typed" and a.get("vals") and len(a["vals"]) == 2:
                out[(name, k["id"], tuple(sorted(map(abs, k["expect"]))))] = a["vals"]
    return out

def load_V(ver):
    return importlib.import_module(f"km_reader{ver}_325")

def typed_sheets(T4, TX):
    """Per set: sid -> [(texts, signed expect)] top rows (as km_plant8) + bottom rows when the bottom texts exist."""
    for name, rows in sets():
        S = {}; typed = {}
        for sid, tx, e in rows:
            se = signed(sid, e)
            if se is None: continue
            S.setdefault(sid, []).append((tx, se))
            if (name, sid, tuple(sorted(map(abs, e)))) in TX: typed.setdefault(sid, []).append(TX[(name, sid, tuple(sorted(map(abs, e))))])
        for sid, cs in S.items():
            t = T4.get(sid)
            if t is None: continue
            xs = sorted({e[0] for _, e in cs}); y = cs[0][1][1]
            if len(cs) == 2 and len({e[1] for _, e in cs}) == 1 and len(xs) == 2:       # both top corners known: bottoms are signed from them
                for c, x in (("SW", xs[0]), ("SE", xs[1])):
                    tx = BT.get(f"{sid}.{c}")
                    if tx is not None: cs.append((tx, [x, y - 50]))
        yield name, S, typed

def run(ver):
    top_only = ver.endswith("top"); V = load_V(ver.replace("top", "")); sheet = V.sheet
    T4 = json.loads((KC / "bottom/targets4.json").read_text()); TX = typed_values()
    global BT; BT = {} if top_only else {k: v for k, v in texts_all().items() if k.endswith((".SW", ".SE"))}
    TXT = {k: v for k, v in texts_all().items() if not (top_only and k.endswith((".SW", ".SE")))}; out = {}; bad = 0; contra_total = 0
    for name, S, typed in typed_sheets(T4, TX):
        fixed = {sid for sid, cs in S.items() if sheet(cs) == "fixed"}
        p = [(sid, s) for sid, cs in S.items() for s in SHIFTS if sheet([(t, shifted(e, s)) for t, e in cs]) == "fixed"]
        # contradiction: a typed pair at a top corner differs from the expected pair of some corner of the fixed cell
        contra = []
        for sid in fixed:
            exp = {tuple(sorted(map(abs, e))) for _, e in S[sid]}
            if any(tuple(sorted(map(abs, v))) not in exp for v in typed.get(sid, [])): contra.append(sid)
        out[name] = dict(sheets=len(S), with_bottom=sum(len(cs) > 2 for cs in S.values()), fixed=len(fixed), plants=len(p), which=p[:20], contradicted_fixed=contra)
        bad += len(p) + len(contra); print(name, {k: v for k, v in out[name].items() if k != "which"}, p[:4])
    S = {}
    for sid, t in T4.items():
        cs = [(TXT[f"{sid}.{c}"], t["expect"][c]) for c in ("NW", "NE", "SW", "SE") if f"{sid}.{c}" in TXT]
        S[t["name"]] = cs
    p = [(n, s) for n, cs in S.items() if n not in SKIP for s in SHIFTS if sheet([(t, shifted(e, s)) for t, e in cs]) == "fixed"]
    verd = {n: sheet(cs) for n, cs in S.items()}
    out["run"] = dict(sheets=len(S), skipped=sorted(SKIP), plants=len(p), which=p, verdicts=dict(Counter(verd.values())),
                      fixed=sorted(n for n, v in verd.items() if v == "fixed"), non_fixed={n: v for n, v in verd.items() if v != "fixed"})
    bad += len(p); print("run", {k: v for k, v in out["run"].items() if k not in ("which", "skipped", "fixed", "non_fixed")}, p[:6])
    out["counted_failures"] = bad; out["verdict"] = "pass" if bad == 0 else "FAIL"; print("version", ver, "counted failures:", bad, out["verdict"])
    (W / f"km-plant10-v{ver}-325.json").write_text(json.dumps(out, indent=1, default=str, ensure_ascii=False))

BT = {}
if __name__ == "__main__":
    run(sys.argv[1])
