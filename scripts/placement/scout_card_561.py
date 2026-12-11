#!/usr/bin/env python3
"""Scout card per sheet from its top-margin text (margin-reads-561.json): number, half, edition, lineage (survey kind,
scale, years, update year, aerial missions), projection note, and a triage category. Fields are machine-read drafts;
accuracy is unmeasured until a blind sample is checked. Writes work/indochine-100k/scout-cards-561.json."""
import json, re
from pathlib import Path
W = Path("work/indochine-100k")
s = open("scripts/placement/margin_read_561.py").read()
g = {"re": re}; exec(s[s.index("PAT = re.compile"):s.index("for name, sid in ids.items():")], g)
reads = json.loads((W / "margin-reads-561.json").read_text())
cell = json.loads((W / "margin-cell-561.json").read_text())["sheets"] if (W / "margin-cell-561.json").exists() else {}
KIND = [("régulier", r"(?<!ir)r[eé]gulier"), ("irrégulier", r"irr[eé]gulier"), ("sketch from air photos", r"esquisse"),
        ("photo mosaic", r"mosa[iï]que"), ("air photos", r"photo"), ("existing documents", r"documentation|d'apr[eè]s")]
def card(n, v):
    top = [(t, b) for t, b in zip(v["lines"], v["boxes"]) if b[1] < 0.75 * max(bb[3] for bb in v["boxes"])]
    text = " | ".join(t for t, _ in top)
    title = max(top, key=lambda tb: tb[1][3] - tb[1][1])[0] if top else None
    lineage = [t for t, b in top if b[0] < 0.45 * v["width"] and t != title and re.search(r"[a-z]{4}", t)]
    L = " ".join(lineage)
    p = g["parse"](v["lines"])
    c = {
        "title": title,
        "number": p and p["number"], "half": p and p["half"], "bis": p and p["b"],
        "provisional_edition": bool(re.search(r"dition\s*Provisoire", text, re.I)),
        "survey_kinds": [k for k, r in KIND if re.search(r, L, re.I)],
        "survey_scales": sorted({int(x.replace(".", "").replace(",", "")) for x in re.findall(r"(\d{2,3}[.,]000)", L)}),
        "years": sorted({int(y) for y in re.findall(r"(?<![\d.])(1[89]\d\d)(?!\d)", L)}),
        "updated": [int(y) for y in re.findall(r"mise\s*[aà]\s*jour\s*en\s*(1[89]\d\d)", L, re.I)],
        "missions": re.findall(r"(HV\.?\s?\d{3,4}|R\.?A\.?F\.?|F\.?I\.?C\.?\s?\d+|Institut\s*G[eé]ogra|Mission[^,;(]{0,30})", L),
        "projection_note": next((t for t, _ in top if re.search(r"Projection", t, re.I)), None),
        "lineage_text": lineage,
    }
    cat = []
    if c["half"] is None: cat.append("whole or odd sheet (no W/E half)")
    if c["bis"]: cat.append("bis sheet (b)")
    if c["provisional_edition"]: cat.append("provisional edition")
    if n in cell and cell[n]["verdict"] == "disagrees": cat.append("catalogue mismatch")
    if p is None: cat.append("number not read")
    c["triage"] = cat or ["standard half sheet"]
    return c
cards = {n: card(n, v) for n, v in reads.items() if "boxes" in v}
(W / "scout-cards-561.json").write_text(json.dumps(cards, indent=1, ensure_ascii=False))
from collections import Counter
print(len(cards), Counter(t for c in cards.values() for t in c["triage"]))
for n in ("Kralanh (W)", "Ban Khana (W)", "Tourakom (W)"):
    if n in cards: print(n, json.dumps({k: v for k, v in cards[n].items() if k != "lineage_text"}, ensure_ascii=False))
