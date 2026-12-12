#!/usr/bin/env python3
"""Local corner-km reader v3 = v2 reading + odd-frame rule (a K-marked value off the printed lattice sends the sheet to a person), 1st edition. Rule: docs/research/km-reader-local-325.md.
  ocr    run PaddleOCR on every dev and test crop at 0/90/270 degrees, cache the raw text (no decisions)
  dev    decide on the development crops and report (tuning allowed here)
  test   score once on the blind crops (km-read-blind-325) against Tuệ's typed values, with planted neighbours"""
import json, re, sys, random
from pathlib import Path
import numpy as np
from PIL import Image
W = Path("work/indochine-100k"); DEV = W / "offgrid-325/printkm"; TB = W / "km-read-blind-325"
CACHE = W / "km-reader-325-ocr.json"
CACHE2 = W / "km-reader-325-ocr-rot.json"
CACHE3 = W / "km-reader-325-ocr-server.json"   # frozen reader: server det+rec, x3, autocontrast + sharpen

def crops():
    cells = {r["id"]: r["cell"] for r in json.loads((W / "offgrid-325/placed-cells.json").read_text())}
    dev = []
    for f in sorted(DEV.glob("*.top_*.jpg")):
        sid, corner = f.stem.split(".")
        if sid in cells:
            x0, y0 = cells[sid]
            dev.append({"file": str(f), "id": sid, "corner": corner, "expect": [x0 + (37.5 if corner == "top_right" else 0), y0 + 50]})
    test = json.loads((TB / "key.json").read_text())
    for t in test: t["file"] = str(TB / "crops" / t["file"])
    return dev, test

def ocr_rot():
    """Same OCR, text kept per rotation (0 = horizontal text, 90/270 = vertical text)."""
    from paddleocr import PaddleOCR
    ocr = PaddleOCR(text_detection_model_name="PP-OCRv5_mobile_det", text_recognition_model_name="PP-OCRv5_mobile_rec",
                    use_doc_orientation_classify=False, use_doc_unwarping=False, use_textline_orientation=False)
    dev, test = crops(); out = json.loads(CACHE2.read_text()) if CACHE2.exists() else {}
    for c in dev + test:
        if c["file"] in out: continue
        im = Image.open(c["file"]).convert("RGB"); im = im.resize((im.width * 2, im.height * 2))
        out[c["file"]] = {str(rot): [str(t) for t in ocr.predict(np.asarray(im.rotate(rot, expand=True)))[0]["rec_texts"]] for rot in (0, 90, 270)}
        CACHE2.write_text(json.dumps(out, ensure_ascii=False))
    print("cached", len(out))

def ocr_server(which):
    from paddleocr import PaddleOCR
    from PIL import ImageOps, ImageFilter
    ocr = PaddleOCR(text_detection_model_name="PP-OCRv5_server_det", text_recognition_model_name="PP-OCRv5_server_rec",
                    use_doc_orientation_classify=False, use_doc_unwarping=False, use_textline_orientation=False)
    dev, test = crops(); out = json.loads(CACHE3.read_text()) if CACHE3.exists() else {}
    for c in (dev if which == "dev" else test):
        if c["file"] in out: continue
        im = Image.open(c["file"]).convert("RGB"); im = im.resize((im.width * 3, im.height * 3), Image.LANCZOS)
        im = ImageOps.autocontrast(im.convert("L")).filter(ImageFilter.SHARPEN).convert("RGB")
        T = []
        for rot in (0, 90, 270): T += [str(t) for t in ocr.predict(np.asarray(im.rotate(rot, expand=True)))[0]["rec_texts"]]
        out[c["file"]] = T; CACHE3.write_text(json.dumps(out, ensure_ascii=False))

def ocr_all():
    from paddleocr import PaddleOCR
    ocr = PaddleOCR(text_detection_model_name="PP-OCRv5_mobile_det", text_recognition_model_name="PP-OCRv5_mobile_rec",
                    use_doc_orientation_classify=False, use_doc_unwarping=False, use_textline_orientation=False)
    dev, test = crops(); out = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    for c in dev + test:
        if c["file"] in out: continue
        im = Image.open(c["file"]).convert("RGB"); im = im.resize((im.width * 2, im.height * 2))
        texts = []
        for rot in (0, 90, 270):
            r = ocr.predict(np.asarray(im.rotate(rot, expand=True)))[0]
            texts += [str(t) for t in r["rec_texts"]]
        out[c["file"]] = texts
        CACHE.write_text(json.dumps(out, ensure_ascii=False))
    print("cached", len(out))

KTOK = re.compile(r"(\d{1,4})(?:[.,]\s?(5))?\s*[KkＫ]\s*(500|5OO|50O)?")
BARE = re.compile(r"(?<![\d.,])([1-9]\d{1,3})(?![\d])")
def numbers(texts):
    """Values printed as '<n> K' (also '112 K 500' = 112.5). Variants: lost decimal comma; one stray leading digit."""
    vals = set()
    for t in texts:
        t = t.replace(" ", "")
        t = re.sub(r"(?<![0-9A-Za-z])[Oo](?=[KkＫ])", "0", t)
        for m in KTOK.finditer(t):
            d = m.group(1); v = float(d) + (0.5 if (m.group(2) or m.group(3)) else 0)
            vals.add(v)
            if not (m.group(2) or m.group(3)) and d.endswith("5") and len(d) >= 2: vals.add(float(d[:-1]) + 0.5)
            if len(d) == 4: vals.add(float(d[1:]) + (0.5 if m.group(2) else 0))
    return vals

RAW = re.compile(r"(\d{1,4})(?:[.,]\s?(5))?\s*[KkＫ][.,]?(5(?!\d)|500)?")
def on_lattice(v):
    return v % 37.5 in (0.0, 25.0) or v % 50 == 0          # x lattice (also +700 false origin), y lattice

def odd_frame(texts):
    """True if a K-marked value is read that is off the lattice in every reading variant (e.g. 171 K, 330 K)."""
    for t in texts:
        t = t.replace(" ", "")
        for m in RAW.finditer(t):
            d = m.group(1); v = float(d) + (0.5 if (m.group(2) or m.group(3)) else 0)
            variants = {v}
            if not m.group(2) and d.endswith("5") and len(d) >= 2: variants.add(float(d[:-1]) + 0.5)
            if len(d) == 4: variants.add(float(d[1:]))
            if len(d) >= 2: variants.add(float(d[1:]))           # one stray leading digit
            if not any(on_lattice(x) for x in variants): return True
    return False

def sheet(verdicts_and_texts):
    """Sheet rule v3: fixed if a corner agrees, none disagrees, and no corner shows an off-lattice K value."""
    vs = [v for v, _ in verdicts_and_texts]
    if any(odd_frame(t) for _, t in verdicts_and_texts): return "odd frame"
    if "disagree" in vs: return "disagree"
    return "fixed" if "agree" in vs else "decline"

def bare(texts):
    return {float(m.group(1)) for t in texts for m in BARE.finditer(t.replace(" ", ""))}

def decide(texts, expect):
    found = numbers(texts); loose = bare(texts); res = []
    for i, step in ((0, 37.5), (1, 50.0)):
        e = abs(expect[i]); cands = {abs(e + k * step) for k in (-2, -1, 0, 1, 2)}
        other = abs(expect[1 - i])
        hit = (cands & found) - ({other} if other != e else set())
        if not hit and not (cands & found):            # fall back to numbers read without their K, only if no K-marked candidate was seen
            hit = (cands & loose) - ({other} if other != e else set())
        res.append(hit.pop() if len(hit) == 1 else None)
    exp = [abs(expect[0]), abs(expect[1])]
    if any(r is not None and r != e for r, e in zip(res, exp)): return "disagree", res
    if all(r is not None and r == e for r, e in zip(res, exp)): return "agree", res
    return "decline", res

def dev():
    C = json.loads(CACHE3.read_text()); d, _ = crops()
    has = [c for c in d if numbers(C[c["file"]])]
    print("crops with any '<n> K' token:", len(has), "of", len(d))
    from collections import Counter
    v = Counter(decide(C[c["file"]], c["expect"])[0] for c in d)
    moved = {"3f82b037", "9308ff93"}
    dis = [(Path(c["file"]).stem, decide(C[c["file"]], c["expect"])[1], c["expect"]) for c in d if decide(C[c["file"]], c["expect"])[0] == "disagree"]
    print(dict(v), "of", len(d)); print("disagree:", dis[:20])
    S = {}
    for c in d: S.setdefault(c["id"], []).append((decide(C[c["file"]], c["expect"])[0], C[c["file"]]))
    from collections import Counter
    print("sheets", len(S), Counter(sheet(v) for v in S.values()))
    print("odd-frame sheets:", [ (sid[:8], [t for _, T in v for t in T if RAW.search(t.replace(' ', ''))]) for sid, v in S.items() if sheet(v) == "odd frame"])

def test():
    ocr_server("test"); C = json.loads(CACHE3.read_text()); _, T = crops()
    ans = {a["i"]: a for a in json.loads((TB / "answers.json").read_text())}
    rng = random.Random(20261212); out = {"sample": [], "edited": [], "planted": []}
    for t in T:
        verdict, res = decide(C[t["file"]], t["expect"]); typed = ans[t["i"]].get("vals")
        row = {"i": t["i"], "name": t["name"], "expect": t["expect"], "typed": typed, "verdict": verdict, "read": res}
        if t["kind"] == "plant":                         # ask with the cell's true value, not the number shown on the crop
            x0, y0 = t["cell"]; e = [x0 + (37.5 if "right" in t["corner"] else 0), y0 + 50]
            row["verdict"], row["read"] = decide(C[t["file"]], e); out["edited"].append(row); continue
        ok = lambda vals: vals and all(r is None or r == abs(v) for r, v in zip(res, vals))
        row["wrong"] = bool(typed) and not (ok(typed) or ok(typed[::-1]))      # swapped order counts as agreeing (blind test rule)
        out["sample"].append(row)
        e = list(t["expect"]); ax = rng.randrange(2); e[ax] += (37.5, 50.0)[ax]
        pv, pr = decide(C[t["file"]], e); out["planted"].append({"i": t["i"], "asked": e, "verdict": pv})
    S = out["sample"]; n = len(S)
    wrong = sum(r["wrong"] for r in S); answered = sum(r["verdict"] in ("agree", "disagree") for r in S)
    plant_agree = sum(p["verdict"] == "agree" for p in out["planted"]); edit_agree = sum(r["verdict"] == "agree" for r in out["edited"])
    from scipy.stats import beta
    summ = {"sample": n, "wrong_accepts": wrong, "wrong_upper95": round(float(beta.ppf(.95, wrong + 1, n - wrong)), 3),
            "answered": answered, "coverage": round(answered / n, 3),
            "agree": sum(r["verdict"] == "agree" for r in S), "disagree": sum(r["verdict"] == "disagree" for r in S),
            "planted_agreed": plant_agree, "edited_agreed": edit_agree}
    summ["verdict_wrong"] = "pass" if wrong == 0 and plant_agree == 0 and edit_agree == 0 else "FAIL"
    summ["verdict_coverage"] = "pass" if answered >= .7 * n else "FAIL"
    (W / "km-reader-325-test.json").write_text(json.dumps({"summary": summ, **out}, indent=1, ensure_ascii=False))
    print(json.dumps(summ, indent=1))

if __name__ == "__main__":
    {"ocr": ocr_all, "ocr-rot": ocr_rot, "dev": dev, "test": test}[sys.argv[1]]()
