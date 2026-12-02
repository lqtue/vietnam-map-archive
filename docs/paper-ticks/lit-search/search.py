"""Lit search for §2 (2 Dec 2026). OpenAlex, free, no key, no contact details sent.
python3 search.py  -> hits.json (all hits, per query), then screen by hand in screen.md."""
import json, urllib.parse, urllib.request
Q = [
 "automatic georeferencing historical map sheets",
 "georeferencing map series graticule coordinates",
 "historical topographic map coordinate labels recognition",
 "map sheet corner detection coordinates OCR",
 "historical map text recognition evaluation error rate",
 "map text spotting historical maps",
 "automatic georeferencing accuracy evaluation topographic maps",
 "reading numbers on topographic maps",
 "historical map processing benchmark",
 "selective classification risk guarantee OCR",
]
out = {}
for q in Q:
    u = "https://api.openalex.org/works?" + urllib.parse.urlencode({"search": q, "per-page": 25, "select": "id,doi,title,publication_year,cited_by_count,abstract_inverted_index,primary_location"})
    r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "lit-search-script"}), timeout=60))
    rows = []
    for w in r["results"]:
        inv = w.get("abstract_inverted_index") or {}
        pos = sorted((p, t) for t, ps in inv.items() for p in ps)
        src = ((w.get("primary_location") or {}).get("source") or {}).get("display_name")
        rows.append({"id": w["id"], "doi": w.get("doi"), "title": w["title"], "year": w["publication_year"],
                     "cites": w["cited_by_count"], "venue": src, "abstract": " ".join(t for _, t in pos)[:900]})
    out[q] = {"total": r["meta"]["count"], "rows": rows}
    print(q, r["meta"]["count"])
json.dump(out, open("hits.json", "w"), indent=1, ensure_ascii=False)
