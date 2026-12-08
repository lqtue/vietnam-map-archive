"""Round 3 (8 Dec 2026): automation framing. OpenAlex, free, no key, no contact details sent. Papers from 2019 on.
Gaps from knowledge/lit/automated-georef-landscape-2026-12-08.md §5. python3 search-auto.py -> hits-auto.json"""
import json, urllib.parse, urllib.request
Q = {
 "E": ["automatic georeferencing historical map series",
       "automated georeferencing topographic map sheets deep learning",
       "georeferencing historical maps feature matching",
       "map sheet corner detection georeferencing neatline",
       "historical map georeferencing control points automatic accuracy"],
 "F": ["crowdsourced georeferencing historical maps quality",
       "georeferencer library map collection volunteer accuracy",
       "IIIF georeference annotation historical maps"],
 "G": ["gold standard questions crowdsourcing quality control annotation",
       "honeypot items annotator quality",
       "attention check annotation workers accuracy"],
 "H": ["selective prediction abstention OCR risk control",
       "human in the loop georeferencing historical maps"],
}
out = {}
for g, qs in Q.items():
    for q in qs:
        u = "https://api.openalex.org/works?" + urllib.parse.urlencode({"search": q, "per-page": 25, "filter": "from_publication_date:2019-01-01",
            "select": "id,doi,title,publication_year,cited_by_count,abstract_inverted_index,primary_location,open_access"})
        r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "lit-search-script"}), timeout=60))
        rows = []
        for w in r["results"]:
            inv = w.get("abstract_inverted_index") or {}
            pos = sorted((p, t) for t, ps in inv.items() for p in ps)
            src = ((w.get("primary_location") or {}).get("source") or {}).get("display_name")
            rows.append({"id": w["id"], "doi": w.get("doi"), "title": w["title"], "year": w["publication_year"], "cites": w["cited_by_count"],
                         "venue": src, "oa": (w.get("open_access") or {}).get("oa_url"), "abstract": " ".join(t for _, t in pos)[:900]})
        out[f"{g}: {q}"] = {"total": r["meta"]["count"], "rows": rows}
        print(g, q, r["meta"]["count"])
json.dump(out, open("hits-auto.json", "w"), indent=1, ensure_ascii=False)
