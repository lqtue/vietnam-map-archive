#!/usr/bin/env python3
"""1st-edition scout, step 3: one scout card per sheet from the margin reads (docs/research/scout-325.md).
Writes work/indochine-100k/scout-cards-325.json keyed by sheet id, and prints the checks of the rule."""
import json, re
from collections import Counter
from pathlib import Path
W = Path("work/indochine-100k"); MW = Path("/Users/airm1/Work/Projects/vietnam-map-archive/work/indochine-100k")
FIX = str.maketrans({"I": "1", "l": "1", "O": "0", "o": "0"})
NUM = re.compile(r"N\s*(?:[°º•·:=?.!oO0]|9(?=\s)|e)?\s*\.?\s*([0-9IlOo]{1,3})(?![0-9])")   # OCR reads N° as "N9 "
KLAB = re.compile(r"(?<![0-9A-Za-z])((?:[0-9]{1,3}|O)(?:[.,][0-9])?)\s*[Kk](?![a-z])")   # OCR reads 0K as OK
YEAR = re.compile(r"(1[89][0-9]{2})(?:\s*[-–]\s*([0-9]{2,4}))?")
MONTHS = "janvier|février|fevrier|mars|avril|mai|juin|juillet|août|aout|septembre|octobre|novembre|décembre|decembre"

def number(lines):
    for t in lines:
        if re.search(r"ind[o0]chine|f\s*\.?\s*l+e|feuille", t, re.I):
            k = t.upper().rfind("N")
            m = NUM.search(t[k:]) if k >= 0 else None
            if m:
                v = m.group(1).translate(FIX)
                if v.isdigit() and 1 <= int(v) <= 300: return int(v), t
    return None, None

def card(sid, r, side={}):
    top = r.get("top", {}).get("lines", []); bot = r.get("bottom", {}).get("lines", [])
    allt = top + bot
    n, src = number(top) if top else (None, None)
    if n is None: n, src = number(bot)
    klabs = [t for t in allt if KLAB.search(t)]
    kside = [t for T in side.values() for t in T if KLAB.search(t)]   # the same strips turned 90/270
    ed = [t for t in allt if re.search(r"[eé]dition|tirage|r[eé]vis|mis\s+[àa]\s+jour|réimpr|reimpr", t, re.I)]
    years = sorted({int(m.group(1)) for t in allt for m in YEAR.finditer(t) if 1880 <= int(m.group(1)) <= 1959})
    ed_year = None
    for t in ed:
        m = re.search(r"(" + MONTHS + r")?\s*(1[89][0-9]{2})", t, re.I)
        if m: ed_year = int(m.group(2)); break
    half = None
    for t in top:
        if re.fullmatch(r"\s*(Ouest|OUEST)\s*", t): half = "W"
        if re.fullmatch(r"\s*(Est|EST)\s*", t): half = "E"
    return dict(sheet=sid, number=n, number_from=src, half=half, style="k-labels" if len(klabs) + len(kside) >= 2 else "unknown",
                k_labels=len(klabs), k_labels_side=len(kside), edition_lines=ed, edition_year=ed_year, years=years,
                survey_lines=[t for t in top if re.search(r"Cap|Lieu|Chef|brigade|lev[ée]|travaux", t, re.I)],
                service=[t for t in allt if re.search(r"Service\s+G[ée]ograph", t, re.I)][:2])

def main():
    R = json.loads((W / "margin-reads-325.json").read_text())
    S = json.loads((W / "margin-side-325.json").read_text()) if (W / "margin-side-325.json").exists() else {}
    C = {sid: card(sid, r, S.get(sid, {})) for sid, r in R.items()}
    (W / "scout-cards-325.json").write_text(json.dumps(C, indent=1, ensure_ascii=False))
    cat = {}
    for f in json.loads((MW / "grid-325/halves.geojson").read_text())["features"]:
        for m in f["properties"]["map_ids"]: cat[m] = (int(re.match(r"\d+", f["properties"]["sheet_number"]).group()), f["properties"]["part"])
    cells = json.loads((W / "cells-325.json").read_text()); byid = {v["sheet"]: (k, v["verdict"]) for k, v in cells.items()}
    read = [c for c in C.values() if c["number"] is not None]
    agree = [c for c in read if c["sheet"] in cat and cat[c["sheet"]][0] == c["number"]]
    dis = [(byid.get(c["sheet"], ("?", None))[0], c["number"], cat.get(c["sheet"]), byid.get(c["sheet"], (None, None))[1], c["number_from"])
           for c in read if c["sheet"] in cat and cat[c["sheet"]][0] != c["number"]]
    false_alarm = [d for d in dis if d[3] == "fixed"]
    print(json.dumps(dict(sheets=len(C), number_read=len(read), style=dict(Counter(c["style"] for c in C.values())),
                          k_from_side_only=sum(c["k_labels"] < 2 and c["style"] == "k-labels" for c in C.values()),
                          sheets_with_a_side_k=sum(c["k_labels_side"] > 0 for c in C.values()),
                          edition_year_read=sum(c["edition_year"] is not None for c in C.values()),
                          agree=len(agree), disagree=len(dis), disagree_on_print_confirmed=len(false_alarm)), indent=1))
    for d in dis: print("  ", d)

if __name__ == "__main__":
    main()
