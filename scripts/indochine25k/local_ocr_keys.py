#!/usr/bin/env python3
"""Stage 0 trial: read the 1:25k survey keys with two local readers and compare with the agent's cards (exploratory).
  run  : PP-OCRv6 (PaddleOCR 3.8, lang fr) on the whole margin; Qwen3-VL-4B-Instruct 4-bit (mlx-vlm, greedy) on its
         upper part -> work/indochine-25k/local-ocr/<draw>.json
  diff : per sector field (surveyor, years), the three reads side by side; a field passes only if all three agree
Runs in the venv at ~/Work/Projects/vma-snapshots/261208-local-ocr-venv (mlx-vlm + paddleocr). Nothing leaves the laptop."""
import json, re, sys, time, unicodedata
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; W = ROOT / "work/indochine-25k"; OUT = W / "local-ocr"
DRAWS = [5, 7, 8, 9, 11, 12, 15]          # the draws whose margin crop holds a survey key (draw 1 has no margin crop)
PROMPT = ("This is the margin of an old French map. Find the block that credits the field surveyors. Transcribe it "
          "exactly, one surveyor per line, as: letter | name | rank and corps | years. Write d° where the map writes d°. "
          "Then the line naming the Chef(s) de Brigade.")


def run():
    from PIL import Image
    from paddleocr import PaddleOCR
    from mlx_vlm import load, generate
    from mlx_vlm.prompt_utils import apply_chat_template
    OUT.mkdir(exist_ok=True)
    ocr = PaddleOCR(lang="fr", use_doc_orientation_classify=False, use_doc_unwarping=False, use_textline_orientation=False)
    rec = {}
    for d in DRAWS:
        f = W / "margins" / f"{d:02d}.jpg"; t = time.time()
        r = ocr.predict(str(f))[0]
        rec[d] = {"pp": [{"text": x, "score": round(float(s), 3), "box": [int(v) for v in b]}
                         for x, s, b in zip(r["rec_texts"], r["rec_scores"], r["rec_boxes"])], "pp_secs": round(time.time() - t, 1)}
    del ocr
    m, p = load("mlx-community/Qwen3-VL-4B-Instruct-4bit")
    for d in DRAWS:
        im = Image.open(W / "margins" / f"{d:02d}.jpg"); im = im.crop((0, 0, im.width, int(im.height * .6)))
        im = im.resize((int(im.width * 1.3), int(im.height * 1.3))); tmp = OUT / f"{d:02d}-in.png"; im.save(tmp)
        t = time.time()
        g = generate(m, p, apply_chat_template(p, m.config, PROMPT, num_images=1), image=[str(tmp)], max_tokens=400,
                     temperature=0.0, verbose=False)
        rec[d]["qwen"] = getattr(g, "text", g); rec[d]["qwen_secs"] = round(time.time() - t, 1)
        (OUT / f"{d:02d}.json").write_text(json.dumps(rec[d], indent=1, ensure_ascii=False))
        print(d, rec[d]["pp_secs"], rec[d]["qwen_secs"], flush=True)


def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]", "", s)


def diff():
    cards = json.loads((W / "cards.json").read_text()); cards = cards if isinstance(cards, list) else list(cards.values())
    by = {c["draw"]: c for c in cards}; rows = []
    for d in DRAWS:
        r = json.loads((OUT / f"{d:02d}.json").read_text())
        pp = norm(" ".join(x["text"] for x in r["pp"]))
        q = {}
        for line in r["qwen"].splitlines():
            f = [x.strip() for x in line.split("|")]
            if len(f) >= 4 and len(f[0]) <= 2:
                q[f[0].lower().strip(".")] = {"surveyor": f[1], "years": f[3]}
        for s in by[d]["lineage"]["sectors"]:
            card_n, card_y = s["surveyor"], re.sub(r"\s*\(d°\)", "", s["years"] or "")
            qq = q.get(s["letter"], {})
            qn = norm(qq.get("surveyor")); qy = re.sub(r"[^0-9-]", "", qq.get("years", ""))
            name = {"card": card_n, "qwen": qq.get("surveyor"), "pp_has_card": norm(card_n) in pp,
                    "pp_has_qwen": bool(qn) and qn in pp}
            name["agree"] = norm(card_n) == qn and name["pp_has_card"]
            yrs = {"card": card_y, "qwen": qq.get("years"),
                   "agree": "d°" in (qq.get("years") or "") or (bool(qy) and norm(card_y) == norm(qy))}
            rows.append({"draw": d, "slug": by[d]["slug"], "letter": s["letter"], "name": name, "years": yrs})
    (OUT / "diff.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False))
    n = len(rows); a = sum(r["name"]["agree"] for r in rows); y = sum(r["years"]["agree"] for r in rows)
    print(f"{n} sectors; surveyor name: all three agree {a}, flagged {n - a}; years: card and Qwen agree {y}, flagged {n - y}")
    for r in rows:
        if not r["name"]["agree"]:
            print(" name ", r["slug"], r["letter"], "card:", r["name"]["card"], "| qwen:", r["name"]["qwen"],
                  "| pp has card:", r["name"]["pp_has_card"], "pp has qwen:", r["name"]["pp_has_qwen"])


if __name__ == "__main__":
    {"run": run, "diff": diff}[sys.argv[1]]()
