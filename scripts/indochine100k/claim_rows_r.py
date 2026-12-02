"""Reproduce the preprint's R rows (claim-ledger.md) from files. Local only, no fetch, no paid call.

cd ~/Work/Projects/vietnam-map-archive/work/indochine-100k
PYTHONPATH=<worktree>/scripts/indochine100k ../ocr/.venv-train/bin/python <worktree>/scripts/indochine100k/claim_rows_r.py [part ...]
parts: g103 g103v4 probe v4s catalogue shift561 (default: all). Writes claim-rows-r.json in this directory (merged by part).

- g103: v3 on the 103 Gemini-proposed, author-confirmed training crops; class of v3's best chain (§7).
- probe: v3 on the 84-crop series-325 probe (label-compare.json); neighbour accepts; Tesseract and Gemini right (§9).
- v4s: v4s on series-325 stage 1 (exploratory; joined chains need tau 6, guard -0.5) (§6).
- catalogue: series-325 sheets whose W box lies east of the E box, and the boxes of the off-target sheets (§8).
- shift561: series-561 sheets where the sheet rule confirms a shifted axis, with crop counts (§8).
"""
import json, re, sys
from collections import Counter
from pathlib import Path

OUT = Path("claim-rows-r.json")
WT = Path(__file__).resolve().parents[2]
parts = sys.argv[1:] or ["g103", "g103v4", "probe", "v4s", "catalogue", "shift561"]
res = json.loads(OUT.read_text()) if OUT.exists() else {}

net = None
def nn():
    global net
    if net is None:
        from tick_nn import load
        net = load("tick-nn3/weights.pt")
    return net


if "g103" in parts:
    import torch
    from PIL import Image
    from tick_nn import lexicon
    from tick_v3 import read_lex_v3
    from tick_score_v2 import accept_v2
    A = json.loads(Path("tick-gemini-train/answers.json").read_text())
    P = {p["crop"]: p for p in json.loads(Path("tick-gemini-train/proposals.json").read_text())}
    C = Counter()
    for c, a in sorted(A.items()):
        if a["answer"] != "y":
            continue
        p = P[c]; t = p["target"]
        e = read_lex_v3(Image.open("tick-harvest-all/crops/" + c), p["axis"], nn())
        lex = lexicon(p["axis"]); best = None
        for ch in e["chains"]:
            lp = torch.tensor(ch["lp"]); i = int(lp.argmax())
            if best is None or lp[i] > best[0]:
                best = (float(lp[i]), lex[i])
        if accept_v2(e, t, 3.0, -1.0, whole=False):
            k = "accepted"
        elif best is None:
            k = "no chain"
        else:
            val, form, _ = best[1]
            k = ("expected, margin too small" if abs(val - t) < 1e-6 and form == "full" else
                 "same value, whole-grade form" if abs(val - t) < 1e-6 else
                 "neighbour (<= 0.2)" if abs(val - t) < 0.25 else "far value")
        C[k] += 1
    res["g103"] = {"n": sum(C.values()), **dict(C.most_common())}
    print("g103", res["g103"])

if "g103v4" in parts:  # v4 on the same 103: joined chains at tau 3 / 4 / 6 (guard -1), plain chains as v3
    from PIL import Image
    from tick_v4 import read_lex_v4
    from tick_score_v2 import pairs
    A = json.loads(Path("tick-gemini-train/answers.json").read_text())
    P = {p["crop"]: p for p in json.loads(Path("tick-gemini-train/proposals.json").read_text())}
    C = Counter()
    for c, a in sorted(A.items()):
        if a["answer"] != "y":
            continue
        p = P[c]; e = read_lex_v4(Image.open("tick-harvest-all/crops/" + c), p["axis"], nn())
        for tj in (3, 4, 6):
            C[tj] += any(x >= (tj if ch["joined"] else 3) and y >= -1
                         for (x, y), ch in zip(pairs(e, p["target"], False), e["chains"]))
    res["g103v4"] = {f"tau_joined_{k}": v for k, v in sorted(C.items())}
    print("g103v4", res["g103v4"])

if "probe" in parts:
    from PIL import Image
    from tick_v3 import read_lex_v3
    from tick_score_v2 import accept_v2
    rows = json.loads(Path("325-graticule/label-compare.json").read_text())["rows"]
    acc = nb = tess = gem = 0
    root = Path.cwd().parents[1]
    for r in rows:
        axis = "longitude" if r["name"].startswith("lon") else "latitude"
        e = read_lex_v3(Image.open(root / r["path"]), axis, nn())
        acc += bool(accept_v2(e, r["expected"], 3.0, -1.0, whole=False))
        nb += sum(bool(accept_v2(e, round(r["expected"] + d, 2), 3.0, -1.0, whole=False)) for d in (-.2, -.1, .1, .2))
        tess += r["local_result"] == "right"; gem += r["gemini_result"] == "right"
    res["probe"] = {"crops": len(rows), "sheets": len({r["sheet"] for r in rows}), "v3_accepted": acc,
                    "v3_neighbour_accepts": nb, "tesseract_right": tess, "gemini_right": gem}
    print("probe", res["probe"])

if "v4s" in parts:
    from PIL import Image
    from tick_nn import lexicon
    from tick_v4 import read_lex_v4
    from tick_score_v2 import pairs
    L = json.loads((WT / "work/indochine-100k/tick-labels-325-stage1-checked.json").read_text())
    def acc(e, v):
        return any(a >= (6 if c["joined"] else 3) and b >= (-0.5 if c["joined"] else -1)
                   for (a, b), c in zip(pairs(e, v, False), e["chains"]))
    cor = fa = lab = sc = 0; fas = []
    for o in L:
        if o["status"] not in ("label", "none"):
            continue
        sc += 1
        e = read_lex_v4(Image.open("tick-325-blind/crops/" + o["crop"]), o["axis"], nn())
        av = [v for v in sorted({round(v, 2) for v, _, _ in lexicon(o["axis"])}) if acc(e, v)]
        if o["status"] == "label":
            lab += 1; l0 = round(o["label"], 2); t = float(o["target"])
            cor += l0 in av and abs(l0 - t) < 1e-6
            bad = [v for v in av if abs(v - l0) > 1e-6]
            if abs(l0 - t) > 1e-6 and round(t, 2) in av:
                bad.append("expected")
            if bad:
                fa += 1; fas.append(o["i"])
        elif av:
            fa += 1; fas.append(o["i"])
    res["v4s"] = {"labelled": lab, "correct": cor, "scored": sc, "false_accepts": fa, "fa_crops": fas}
    print("v4s", res["v4s"])

if "catalogue" in parts:
    cw = json.loads(Path("grid-325/map-crosswalk.json").read_text())
    d = json.loads(Path("sources/serie-325.json").read_text())
    recs = {str(x["fkey"]): x for v in d["cells"].values() for x in v}
    PARIS = 2 + 20 / 60 + 14.025 / 3600  # Paris meridian, degrees east of Greenwich
    def g(s):  # CartoMundi unimarc 'e1051200' = 105 deg 12' 00" east of Greenwich
        m = re.match(r"[ewns](\d{3})(\d{2})(\d{2})", s or "")
        return int(m[1]) + int(m[2]) / 60 + int(m[3]) / 3600 if m else None
    by, boxes = {}, {}
    for c in cw:
        u = (recs.get(c["fkey"]) or {}).get("unimarc") or {}
        w, e = g(u.get("w")), g(u.get("e"))
        if w is None:
            continue
        by.setdefault(c["sheet_number"], {}).setdefault(c["part"], set()).add(round(w, 3))
        gr = lambda x: round((x - PARIS) / 0.9, 2)  # degrees east of Greenwich -> grades east of Paris
        boxes.setdefault(f'{c["sheet_number"]} {c["part"]}', []).append(
            {"fkey": c["fkey"], "title": c["title"], "w_deg": round(w, 3), "w_gr": gr(w), "e_gr": gr(e) if e else None})
    both = [s for s, p in by.items() if "W" in p and "E" in p]
    sw = sorted((s for s in both if min(by[s]["W"]) > max(by[s]["E"])), key=int)
    mapped = {c["sheet_number"] for c in cw if c["map_id"]}
    res["catalogue"] = {"sheets_both_halves": len(both), "w_east_of_e": sw, "w_east_of_e_with_map": sorted(set(sw) & mapped, key=int),
                        "boxes": {k: boxes.get(k) for k in ("35 E", "85 W", "85 E", "88 W", "88 E", "159 W")}}
    print("catalogue", json.dumps(res["catalogue"], ensure_ascii=False, indent=1))

if "shift561" in parts:
    from tick_score_v2 import accept_v2
    from scipy.stats import binom
    ent = json.loads(Path("tick-v3-all/entries.json").read_text())
    meta = json.loads(Path("tick-v3-all/accepts.json").read_text())
    sg = json.loads(Path("tick-v3-all/sheet-gate.json").read_text())
    p0, nh, eps = sg["p0_upper95"], sg["n_hyp"], sg["eps"]
    SH = [round(s * k / 10, 1) for k in range(1, 11) for s in (1, -1)]
    acc = lambda c, v: bool(accept_v2(ent[c], v, 3.0, -1.0, whole=False))
    units = {}
    for c, m in meta.items():
        if c in ent:
            units.setdefault((m["map_id"], m["axis"]), {}).setdefault(round(m["target"], 1), []).append(c)
    out = []
    for (mid, ax), vals in units.items():
        for d in SH:
            k = sum(any(acc(c, round(v + d, 1)) for c in cs) for v, cs in vals.items())
            sf = float(binom.sf(k - 1, len(vals), p0)) if k else 1.0
            if nh * sf <= eps / 2:
                crops = [c for cs in vals.values() for c in cs]
                m = meta[crops[0]]
                out.append({"name": m["name"], "group": m["group"], "axis": ax, "shift": d, "values": len(vals), "confirmed": k,
                            "crops": len(crops), "crops_shift_accepted": sum(acc(c, round(meta[c]["target"] + d, 1)) for c in crops),
                            "crops_expected_accepted": sum(acc(c, round(meta[c]["target"], 1)) for c in crops)})
    single = []  # every crop with any shifted accept (Kralanh (W) is one crop, below the rule)
    for (mid, ax), vals in units.items():
        for v, cs in vals.items():
            for c in cs:
                hit = [d for d in SH if acc(c, round(v + d, 1))]
                if hit:
                    single.append({"name": meta[c]["name"], "group": meta[c]["group"], "axis": ax, "target": v,
                                   "shifts": hit, "expected_accepted": acc(c, v)})
    res["shift561"] = {"rule_confirmed": sorted(out, key=lambda r: (r["group"], r["name"])),
                       "crops_with_shift_accept": sorted(single, key=lambda r: (r["group"], r["name"], r["target"]))}
    for r in res["shift561"]["rule_confirmed"]:
        print("shift561 rule", r)
    for r in res["shift561"]["crops_with_shift_accept"]:
        print("shift561 crop", r)

OUT.write_text(json.dumps(res, indent=1, ensure_ascii=False))
