#!/usr/bin/env python3
"""1st edition (series 325): corner fix candidate from Tuệ's look sitting. Rule: docs/research/corner-fix-325.md (committed before the build).
Candidate only: files go to work/indochine-100k/corner-fix-325/ (git-ignored). Nothing is written to Allmaps, Supabase, R2 or the site.
Run from the repo root.
  python3 scripts/indochine100k/corner_fix_325.py build    -> corner-fix-325/{ready,held}/<id>.json + build.json + report.txt
  python3 scripts/indochine100k/corner_fix_325.py join     -> join.json (+ printed summary): seam gap before/after on every pair
  python3 scripts/indochine100k/corner_fix_325.py ground   -> ground.json: the 7 Dec blind ground-check clicks, live vs candidate
  python3 scripts/indochine100k/corner_fix_325.py figure   -> corner-fix-325/before-after.png"""
import json, math, sys
from collections import defaultdict
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parents[2] / "scripts/lib"))
import georef_annotation as GA

ROOT = HERE.parents[2] / "work/indochine-100k"
AUD = ROOT / "corner-audit-325"
YN = AUD / "yn-union"
LIVE = ROOT / "first-325/live-after-write-2026-12-07.json"
RUN = ROOT / "side-strips-325/run.json"
OUT = ROOT / "corner-fix-325"
NOISE_PX = 3.0                     # a click's own noise; moves up to this are not applied
CORN = ["NW", "NE", "SE", "SW"]   # mask polygon order
GRID_IDX = {"NW": (0, 0), "NE": (4, 0), "SW": (0, 4), "SE": (4, 4)}   # (i, j): column from west, row from north


def load_live():
    d = json.loads(LIVE.read_text())
    names = {r["id"]: r["name"] for r in d["first"]}
    return d["ann"], names


def mask_of(ann):
    sel = ann["items"][0]["target"]["selector"]["value"]
    pts = sel.split('points="')[1].split('"')[0].split()
    return [tuple(float(v) for v in p.split(",")) for p in pts]


def size_of(ann):
    s = ann["items"][0]["target"]["source"]
    return s["id"], s["width"], s["height"]


def answers():
    """(sheet, corner) -> dict(corr=[x, y] or None, ans='y'|'n'|'s'|'none')  from non-plant items only."""
    items = json.loads((YN / "items.json").read_text())["items"]
    an = json.loads((YN / "answers.json").read_text())
    out = {}
    for w in items:
        if w["plant"]:
            continue
        a = an.get(str(w["n"]))
        key = (w["sheet"], w["corner"])
        if not a:
            out[key] = dict(corr=None, ans="none", live=w["live"]); continue
        if a["answer"] == "y":
            corr = list(w["shown_full"])
        elif a["answer"] == "n" and "x" in a:
            corr = [w["x0"] + a["x"], w["y0"] + a["y"]]
        else:
            corr = None
        out[key] = dict(corr=corr, ans=a["answer"], live=w["live"], n=w["n"], kind=w.get("kind"))
    return out


def moves_for(sid, mask, ans):
    """corner -> (dx, dy) applied (moves above NOISE_PX only)."""
    mv = {}
    for c, p in zip(CORN, mask):
        a = ans.get((sid, c))
        if a and a["corr"] is not None and math.dist(a["corr"], p) > NOISE_PX:
            mv[c] = (a["corr"][0] - p[0], a["corr"][1] - p[1])
    return mv


def build_one(ann, mv):
    iiif, w, h = size_of(ann)
    mask = mask_of(ann)
    body = ann["items"][0]["body"]
    feats = body["features"]
    disp = {c: np.array(mv.get(c, (0.0, 0.0))) for c in CORN}
    gcps = []
    for idx, f in enumerate(feats):
        i, j = idx % 5, idx // 5
        u, v = i / 4, j / 4
        d = (1 - u) * (1 - v) * disp["NW"] + u * (1 - v) * disp["NE"] + (1 - u) * v * disp["SW"] + u * v * disp["SE"]
        px = np.array(f["properties"]["resourceCoords"], float) + d
        gcps.append(((px[0], px[1]), tuple(f["geometry"]["coordinates"])))
    new_mask = [(p[0] + mv.get(c, (0, 0))[0], p[1] + mv.get(c, (0, 0))[1]) for c, p in zip(CORN, mask)]
    outside = float(max(0, max(-p[0] for p in new_mask), max(-p[1] for p in new_mask), max(p[0] - w for p in new_mask), max(p[1] - h for p in new_mask)))
    clipped = [(min(max(x, 0), w), min(max(y, 0), h)) for x, y in new_mask]
    tr = body.get("transformation") or {"type": "thinPlateSpline"}
    return GA.annotation(iiif, w, h, gcps, clipped, tr), outside, new_mask


def side_checks(old_mask, new_mask):
    """list of failed checks for the corrected frame (NW, NE, SE, SW)."""
    why = []
    o, n = np.array(old_mask), np.array(new_mask)
    for a, b, nm in [(0, 1, "top"), (1, 2, "right"), (2, 3, "bottom"), (3, 0, "left")]:
        lo, ln = np.hypot(*(o[b] - o[a])), np.hypot(*(n[b] - n[a]))
        if abs(ln / lo - 1) > 0.025:
            why.append(f"{nm} side {100 * (ln / lo - 1):+.1f}%")
    def ang(p, q):
        return math.atan2(q[1] - p[1], q[0] - p[0])
    top, bot = ang(n[0], n[1]), ang(n[3], n[2])
    lef, rig = ang(n[0], n[3]) - math.pi / 2, ang(n[1], n[2]) - math.pi / 2
    if abs(math.tan(top) - math.tan(bot)) > 0.01:
        why.append(f"top/bottom slopes differ {abs(math.tan(top) - math.tan(bot)):.3f}")
    if abs(math.tan(lef) - math.tan(rig)) > 0.01:
        why.append(f"left/right slopes differ {abs(math.tan(lef) - math.tan(rig)):.3f}")
    for nm, d in (("top-left", top - lef), ("top-right", top - rig), ("bottom-left", bot - lef), ("bottom-right", bot - rig)):
        if abs(math.tan(d)) > 0.01:
            why.append(f"{nm} not square {abs(math.tan(d)):.3f}")
    return why


def build():
    import shutil
    sys.path.insert(0, str(HERE.parent))
    import blind_561 as B
    live, names = load_live()
    ans = answers()
    if OUT.exists():
        for d in ("ready", "held"):
            shutil.rmtree(OUT / d, ignore_errors=True)
    for d in ("ready", "held"):
        (OUT / d).mkdir(parents=True, exist_ok=True)
    rows, n_ready, n_held = [], 0, 0
    for sid in sorted(live):
        ann = live[sid]
        mask = mask_of(ann)
        mv = moves_for(sid, mask, ans)
        if not mv:
            continue
        new, outside, new_mask = build_one(ann, mv)
        why = []
        if outside > 25:
            why.append(f"mask {outside:.0f} px outside the scan")
        why += side_checks(mask, new_mask)
        big = max(math.hypot(*v) for v in mv.values())
        if big > 100:
            why.append(f"a corner moves {big:.0f} px")
        # fold and corner checks on the warp
        f = B.warp(new)
        feats = new["items"][0]["body"]["features"]
        px = np.array([q["properties"]["resourceCoords"] for q in feats], float)
        ll = np.array([q["geometry"]["coordinates"] for q in feats], float)
        err = f(px) - ll
        e_m = float(np.max(np.hypot(err[:, 0] * 111320 * np.cos(np.radians(ll[:, 1])), err[:, 1] * 110574)))
        if e_m > 1.0:
            why.append(f"control points not reproduced ({e_m:.1f} m)")
        # Jacobian sign over a 9 x 9 grid in the mask quad
        P = np.array(new_mask); gx = np.linspace(0, 1, 9)
        g = np.array([[(1 - u) * (1 - v) * P[0] + u * (1 - v) * P[1] + u * v * P[2] + (1 - u) * v * P[3] for u in gx] for v in gx])
        L = f(g.reshape(-1, 2)).reshape(9, 9, 2)
        de, dn = np.diff(L[:, :, 0], axis=1), np.diff(L[:, :, 1], axis=0)
        if (de <= 0).any() or (dn >= 0).any():
            why.append("warp folds (east does not increase along x or north not decrease along y)")
        # how far the interior moves against live (centre, m)
        wl = B.warp(ann)
        q = np.vstack([P.mean(0), P])
        a, b = wl(q), f(q)
        dm = np.hypot((a[:, 0] - b[:, 0]) * 111320 * np.cos(np.radians(b[:, 1])), (a[:, 1] - b[:, 1]) * 110574)
        (OUT / ("held" if why else "ready") / f"{sid}.json").write_text(json.dumps(new, ensure_ascii=False))
        n_held += bool(why); n_ready += not why
        rows.append(dict(id=sid, name=names[sid], moves={c: [round(v[0], 1), round(v[1], 1)] for c, v in mv.items()},
                         max_move_px=round(big, 1), centre_move_m=round(float(dm[0])), worst_corner_move_m=round(float(dm[1:].max())),
                         held=why))
    summ = dict(sheets_rebuilt=len(rows), ready=n_ready, held=n_held, corners_moved=sum(len(r["moves"]) for r in rows),
                live_snapshot=str(LIVE.name), noise_px=NOISE_PX)
    (OUT / "build.json").write_text(json.dumps({"summary": summ, "rows": rows}, indent=1, ensure_ascii=False))
    mp = np.array([math.hypot(*v) for r in rows for v in r["moves"].values()])
    lines = [json.dumps(summ), f"corner moves (px) median {np.median(mp):.1f} p90 {np.percentile(mp, 90):.1f} max {mp.max():.1f}; "
             f"over 6 px {int((mp > 6).sum())}, over 20 px {int((mp > 20).sum())}"]
    for r in rows:
        if r["held"]:
            lines.append(f"HELD {r['name']}: {'; '.join(r['held'])}")
    for r in sorted(rows, key=lambda r: -r["max_move_px"])[:10]:
        lines.append(f"  {r['name']}: {r['moves']} (centre {r['centre_move_m']} m, worst corner {r['worst_corner_move_m']} m)")
    (OUT / "report.txt").write_text("\n".join(lines))
    print("\n".join(lines))


# ---------------------------------------------------------------- join check

def tstate():
    """per (sid, corner): live, applied corner (new), best-known corner T, from the finders' run.json and Tuệ's answers."""
    live, names = load_live()
    ans = answers()
    rows = json.loads(RUN.read_text())
    out = {}
    for r in rows:
        key = (r["sid"], r["c"])
        a = ans.get(key)
        lv = tuple(r["live"])
        mask = mask_of(live[r["sid"]])
        lv = mask[CORN.index(r["c"])]
        t = None
        if a and a["corr"] is not None:
            t = tuple(a["corr"])
        elif a and a["ans"] == "s":          # Tuệ could not tell: the finder is not trusted here (60-80 px answers), live stands
            t = lv
        elif r["ok"]:
            t = tuple(r["new"])
        elif r["old_ok"] and r["old_new"]:
            t = tuple(r["old_new"])
        else:
            t = lv
        applied = a and a["corr"] is not None and math.dist(a["corr"], lv) > NOISE_PX
        new = tuple(a["corr"]) if applied else lv
        out[key] = dict(sid=r["sid"], name=r["name"], c=r["c"], live=lv, new=new, T=t, mx=r["mx"], my=r["my"], ground=r["ground"],
                        reviewed=bool(a and a["corr"] is not None), applied=bool(applied))
    return out


def err(s, state):
    return np.array([(s["T"][0] - s[state][0]) * s["mx"], -(s["T"][1] - s[state][1]) * s["my"]])


def join():
    S = tstate()
    rows = [s for s in S.values() if s["ground"]]
    pairs = []
    for i, a in enumerate(rows):
        for b in rows[i + 1:]:
            if a["sid"] == b["sid"]:
                continue
            ga, gb = a["ground"], b["ground"]
            if math.hypot((ga[0] - gb[0]) * 111320 * math.cos(math.radians(ga[1])), (ga[1] - gb[1]) * 110574) <= 50:
                g0 = float(np.hypot(*(err(a, "live") - err(b, "live"))))
                g1 = float(np.hypot(*(err(a, "new") - err(b, "new"))))
                pairs.append(dict(a=f"{a['name']} {a['c']}", b=f"{b['name']} {b['c']}", sa=a["sid"], sb=b["sid"], before=g0, after=g1,
                                  both_applied=a["applied"] and b["applied"], any_applied=a["applied"] or b["applied"]))
    def st(v):
        v = np.array(v)
        return dict(n=len(v), median=round(float(np.median(v)), 1), p90=round(float(np.percentile(v, 90)), 1), max=round(float(v.max()), 1),
                    over50=int((v > 50).sum()), over100=int((v > 100).sum()), over200=int((v > 200).sum()))
    res = dict(corner_pairs=len(pairs))
    res["all_before"] = st([p["before"] for p in pairs])
    res["all_after"] = st([p["after"] for p in pairs])
    for nm, sel in (("both_applied", [p for p in pairs if p["both_applied"]]),
                    ("one_applied", [p for p in pairs if p["any_applied"] and not p["both_applied"]]),
                    ("none_applied", [p for p in pairs if not p["any_applied"]])):
        if sel:
            res[nm + "_before"], res[nm + "_after"] = st([p["before"] for p in sel]), st([p["after"] for p in sel])
    worse = sorted([p for p in pairs if p["after"] > p["before"] + 1e-6], key=lambda p: p["before"] - p["after"])
    res["worse_count"] = len(worse)
    res["worse_over20"] = sum(p["after"] - p["before"] > 20 for p in worse)
    # per neighbouring sheet pair: larger of its shared corners
    sp = defaultdict(lambda: [0.0, 0.0, None])
    for p in pairs:
        k = tuple(sorted((p["sa"], p["sb"])))
        v = sp[k]; v[0] = max(v[0], p["before"]); v[1] = max(v[1], p["after"]); v[2] = (p["a"].rsplit(" ", 1)[0], p["b"].rsplit(" ", 1)[0])
    sheetpairs = [dict(a=v[2][0], b=v[2][1], before=v[0], after=v[1]) for v in sp.values()]
    res["sheet_pairs"] = len(sheetpairs)
    res["sheet_pairs_before"], res["sheet_pairs_after"] = st([p["before"] for p in sheetpairs]), st([p["after"] for p in sheetpairs])
    res["sheet_pairs_worse_over20"] = sum(p["after"] - p["before"] > 20 for p in sheetpairs)
    res["worst15_after"] = [dict(a=p["a"], b=p["b"], before=round(p["before"]), after=round(p["after"]), both_applied=p["both_applied"])
                            for p in sorted(pairs, key=lambda p: -p["after"])[:15]]
    res["worst15_sheet_pairs_after"] = [dict(a=p["a"], b=p["b"], before=round(p["before"]), after=round(p["after"]))
                                        for p in sorted(sheetpairs, key=lambda p: -p["after"])[:15]]
    res["worse"] = [dict(a=p["a"], b=p["b"], before=round(p["before"], 1), after=round(p["after"], 1)) for p in worse]
    # corners not reviewed by Tuệ: where the T comes from a finder only
    res["corners"] = dict(total=len(S), reviewed=sum(s["reviewed"] for s in S.values()), applied=sum(s["applied"] for s in S.values()),
                          sheets_applied=len({s["sid"] for s in S.values() if s["applied"]}))
    (OUT / "join.json").write_text(json.dumps(dict(summary=res, pairs=pairs, sheet_pairs=sheetpairs), indent=1))
    print(json.dumps(res, indent=1, ensure_ascii=False))


# ---------------------------------------------------------------- independent check

def ground():
    sys.path.insert(0, str(HERE.parent))
    import blind_561 as B
    live, names = load_live()
    P = json.loads((ROOT / "first-325/points.json").read_text())["sheets"]
    rebuilt = {}
    for d in ("ready", "held"):
        for f in (OUT / d).glob("*.json"):
            rebuilt[f.stem] = (json.loads(f.read_text()), d)
    rows, a_all, b_all = [], [], []
    for sid, v in P.items():
        if sid not in rebuilt or not v["pairs"] or sid not in live:
            continue
        lat, lon = np.array([p["modern"] for p in v["pairs"]], float).T
        px = [p["pixel"] for p in v["pairs"]]
        out = []
        for ann in (live[sid], rebuilt[sid][0]):
            at = B.warp(ann)(px)
            out.append(np.hypot((lon - at[:, 0]) * 111320 * np.cos(np.radians(lat)), (lat - at[:, 1]) * 110574))
        a_all += list(out[0]); b_all += list(out[1])
        rows.append(dict(name=names[sid], points=len(px), live_median=round(float(np.median(out[0]))), cand_median=round(float(np.median(out[1]))),
                         change_m=[round(float(c - a)) for a, c in zip(*out)], in_ready=rebuilt[sid][1] == "ready"))
    res = dict(sheets=len(rows), points=len(a_all))
    if a_all:
        res.update(live_median=round(float(np.median(a_all))), cand_median=round(float(np.median(b_all))),
                   live_p90=round(float(np.percentile(a_all, 90))), cand_p90=round(float(np.percentile(b_all, 90))),
                   worst_sheet_rise=max(r["cand_median"] - r["live_median"] for r in rows),
                   point_change_m=dict(median=round(float(np.median(np.array(b_all) - np.array(a_all)))), max_abs=round(float(np.max(np.abs(np.array(b_all) - np.array(a_all))))))
                   )
    res["sheets_rows"] = rows
    (OUT / "ground.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    print(json.dumps(res, indent=1, ensure_ascii=False))


# ---------------------------------------------------------------- figure

def figure():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from PIL import Image
    live, names = load_live()
    ans = answers()
    cand = []
    for (sid, c), a in ans.items():
        if a["corr"] is None or sid not in live:
            continue
        p = mask_of(live[sid])[CORN.index(c)]
        d = math.dist(a["corr"], p)
        if d > NOISE_PX:
            cand.append((d, sid, c, p, a["corr"]))
    cand.sort(reverse=True)
    pick = cand[:6]
    pa = [x for x in ans.items() if names.get(x[0][0], "").startswith("Pa -Kha (E)") and x[0][1] == "NE"]
    tiles = [(d, sid, c, p, q, "") for d, sid, c, p, q in pick]
    if pa:
        (sid, c), a = pa[0]
        p = mask_of(live[sid])[CORN.index(c)]
        tiles.append((math.dist(a["corr"], p) if a["corr"] else 0.0, sid, c, p, a["corr"] or p, "  (Tuệ's click; finder was 84 px off)"))
    J = json.loads((OUT / "join.json").read_text())
    fig, ax = plt.subplots(2, 4, figsize=(20, 10.5))
    ax = ax.ravel()
    for k, (d, sid, c, p, q, note) in enumerate(tiles):
        x0, y0 = json.loads((AUD / "crops" / f"{sid}_{c}.json").read_text())
        im = Image.open(AUD / "crops" / f"{sid}_{c}.png")
        cx, cy = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
        half = max(60, d * 0.8 + 30)
        l, t = int(cx - x0 - half), int(cy - y0 - half)
        box = (max(0, l), max(0, t), min(im.width, l + int(2 * half)), min(im.height, t + int(2 * half)))
        ax[k].imshow(im.crop(box), cmap="gray", extent=(x0 + box[0], x0 + box[2], y0 + box[3], y0 + box[1]))
        ax[k].plot(*p, "+", color="red", ms=22, mew=2, label="live")
        ax[k].plot(*q, "+", color="lime", ms=22, mew=2, label="candidate")
        ax[k].set_title(f"{names[sid]} {c}: {d:.0f} px ({d * 8.5:.0f} m){note}", fontsize=11)
        ax[k].tick_params(labelsize=7)
        if k == 0:
            ax[k].legend(loc="lower right")
    a_ = np.sort([p["before"] for p in J["pairs"]]); b_ = np.sort([p["after"] for p in J["pairs"]])
    ax[7].plot(a_, np.arange(1, len(a_) + 1) / len(a_), color="red", label="before (live)")
    ax[7].plot(b_, np.arange(1, len(b_) + 1) / len(b_), color="green", label="after (candidate)")
    ax[7].set_xscale("symlog", linthresh=10); ax[7].set_xlabel("estimated seam gap at a shared corner (m)"); ax[7].set_ylabel("share of pairs")
    ax[7].set_title("seam gaps, all shared-corner pairs\n(after is 0 by construction where both corners were fixed)", fontsize=11)
    ax[7].legend(); ax[7].grid(alpha=.3)
    fig.suptitle("1st edition (325): live corner (red) against corrected corner (green): six biggest moves, Pa -Kha (E) NE, and seam gaps", fontsize=13)
    fig.tight_layout()
    fig.savefig(OUT / "before-after.png", dpi=90)
    print(OUT / "before-after.png")


if __name__ == "__main__":
    {"build": build, "join": join, "ground": ground, "figure": figure}[sys.argv[1]]()
