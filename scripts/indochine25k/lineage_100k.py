#!/usr/bin/env python3
"""Lineage vs error, 2nd edition 1:100k (rule: docs/research/lineage-100k.md).
  fetch  : top-left margin note of every sheet with an accepted height fit -> montages (no shifts shown)
  score  : notes.json (read by Claude) + height-fit shifts -> score.json"""
import json, sys, random
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve(); ROOT = HERE.parents[2]
W = ROOT / "work/lineage-100k"
T = Path.home() / "Work/Projects/vma-indochine/work/indochine-100k"
SHARED = np.array([514.0, -27.0])


def rows():
    out = []
    for p in ("terrain-grid-561.part0.json", "terrain-grid-561.part1.json"):
        out += [r for r in json.loads((T / p).read_text()) if r.get("accepted")]
    out.sort(key=lambda r: r["name"])
    return out


def fetch():
    sys.path.insert(0, str(Path.home() / "Work/Projects/vietnam-map-archive/work/core"))
    from vma_core.iiif import fetch_crop, _cached_info
    from PIL import Image, ImageDraw
    R = rows(); W.mkdir(exist_ok=True); (W / "crops").mkdir(exist_ok=True)
    idx = [{"i": i, "sheet": r["sheet"], "name": r["name"]} for i, r in enumerate(R)]
    (W / "index.json").write_text(json.dumps(idx, indent=1, ensure_ascii=False))
    for o in idx:
        p = W / "crops" / f"{o['i']:03d}.jpg"
        if p.exists():
            continue
        b = f"https://iiif.maparchive.vn/iiif/{o['sheet']}"
        try:
            i = _cached_info(b); w, h = i["width"], i["height"]
            fetch_crop(b, 0, 0, int(.42 * w), int(.085 * h), size=1300).save(p, quality=88)
        except Exception as e:
            print("fail", o["name"], e)
    crops = sorted((W / "crops").glob("*.jpg"))
    for m in range(0, len(crops), 6):
        ims = [Image.open(c) for c in crops[m:m + 6]]
        H = sum(im.height for im in ims) + 30 * len(ims)
        sh = Image.new("RGB", (1300, H), "white"); y = 0; d = ImageDraw.Draw(sh)
        for c, im in zip(crops[m:m + 6], ims):
            d.text((5, y + 5), c.stem + "  " + idx[int(c.stem)]["name"], fill=(200, 0, 0)); y += 30
            sh.paste(im, (0, y)); y += im.height
        sh.save(W / f"montage-{m // 6:02d}.jpg", quality=85)
    print(len(idx), "sheets;", len(crops), "crops")


def score():
    """Test 1 (pass/kill as the rule), with mixed sheets in and out and the 27 blind-test sheets in and out; test 2 and SU
    reported. Classes come from classes.tsv, committed before this ran."""
    from scipy.stats import mannwhitneyu
    cls = {}
    for line in (W / "classes.tsv").read_text().splitlines():
        if line.startswith("#") or line.startswith("idx"):
            continue
        f = line.split("\t")
        cls[int(f[0])] = {"class": f[2], "mixed": f[3] == "1", "years": f[4]}
    idx = json.loads((W / "index.json").read_text())
    by = {r["sheet"]: r for r in rows()}
    blind = {k for k, v in json.loads((T / "blind-561/points.json").read_text())["sheets"].items() if v.get("pairs")}
    D = []
    for o in idx:
        r = by[o["sheet"]]; c = cls[o["i"]]
        own = np.array([r["east_m"], r["north_m"]])
        D.append({**c, "name": o["name"], "sheet": o["sheet"], "own": own.round(1).tolist(),
                  "r": float(np.hypot(*(own - SHARED))), "blind": o["sheet"] in blind})

    def test(sel, label):
        am = [d["r"] for d in sel if d["class"] in ("A", "M")]; s = [d["r"] for d in sel if d["class"] == "S"]
        if not am or not s:
            return {"set": label, "n_AM": len(am), "n_S": len(s)}
        p = float(mannwhitneyu(am, s, alternative="greater").pvalue)
        ratio = float(np.median(am) / np.median(s))
        v = "pass" if p < 0.05 and ratio >= 1.5 else "kill" if p >= 0.2 or ratio < 1.2 else "unclear"
        return {"set": label, "n_AM": len(am), "n_S": len(s), "median_AM": round(float(np.median(am))),
                "median_S": round(float(np.median(s))), "ratio": round(ratio, 2), "p": round(p, 4), "verdict": v}

    out = {"test1": [test(D, "all"), test([d for d in D if not d["mixed"]], "mixed out"),
                     test([d for d in D if not d["blind"]], "blind-test sheets out")]}
    for k in ("S", "SU", "A", "M", "O"):
        v = [d["r"] for d in D if d["class"] == k]
        out.setdefault("by_class", {})[k] = {"n": len(v), "median_r": round(float(np.median(v))) if v else None,
                                             "p90_r": round(float(np.percentile(v, 90))) if v else None}
    # test 2: survey-campaign groups (first year printed, by decade) among S and SU; between-group share vs shuffle
    sv = [d for d in D if d["class"] in ("S", "SU")]
    import re
    g = [re.search(r"(19\d\d)", d["years"]).group(1)[:3] if re.search(r"(19\d\d)", d["years"]) else "?" for d in sv]
    X = np.array([d["own"] for d in sv])

    def share(lab):
        tot = ((X - X.mean(0)) ** 2).sum(); b = 0.0
        for k in set(lab):
            m = np.array([l == k for l in lab]); b += m.sum() * ((X[m].mean(0) - X.mean(0)) ** 2).sum()
        return b / tot
    obs = share(g); rng = random.Random(20261208); null = []
    for _ in range(1000):
        h = g[:]; rng.shuffle(h); null.append(share(h))
    out["test2"] = {"n": len(sv), "groups": {k: g.count(k) for k in sorted(set(g))}, "share": round(obs, 3),
                    "shuffle_p": round(sum(x >= obs for x in null) / 1000, 3)}
    out["sheets"] = D
    (W / "score.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps({k: v for k, v in out.items() if k != "sheets"}, indent=1))


if __name__ == "__main__":
    {"fetch": fetch, "score": score}[sys.argv[1]]()
