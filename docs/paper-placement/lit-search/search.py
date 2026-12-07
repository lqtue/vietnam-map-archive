"""Lit search for §2 of the placement preprint (7 Dec 2026). OpenAlex, free, no key, no contact details sent.
Rule: RULE.md (written first). python3 search.py -> hits.json; screen by hand in screen.md."""
import json, urllib.parse, urllib.request
Q = {
 "A": ["historical topographic map datum shift georeferencing",
       "geodetic datum historical military map series transformation",
       "old map projection reconstruction datum parameters",
       "historical triangulation origin longitude error maps"],
 "B": ["positional accuracy historical maps check points",
       "planimetric accuracy old maps assessment",
       "accuracy assessment georeferenced historical map independent points",
       "map positional accuracy standard independent check points"],
 "C": ["Service géographique de l'Indochine",
       "French Indochina topographic map survey triangulation",
       "Indochina 1:100000 map historical",
       "colonial topographic maps Vietnam Laos Cambodia"],
 "D": ["preregistration geography GIScience reproducibility",
       "blind evaluation historical map processing ground truth"],
}
out = {}
for g, qs in Q.items():
    for q in qs:
        u = "https://api.openalex.org/works?" + urllib.parse.urlencode({"search": q, "per-page": 25, "select": "id,doi,title,publication_year,cited_by_count,abstract_inverted_index,primary_location"})
        r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "lit-search-script"}), timeout=60))
        rows = []
        for w in r["results"]:
            inv = w.get("abstract_inverted_index") or {}
            pos = sorted((p, t) for t, ps in inv.items() for p in ps)
            src = ((w.get("primary_location") or {}).get("source") or {}).get("display_name")
            rows.append({"id": w["id"], "doi": w.get("doi"), "title": w["title"], "year": w["publication_year"],
                         "cites": w["cited_by_count"], "venue": src, "abstract": " ".join(t for _, t in pos)[:900]})
        out[f"{g}: {q}"] = {"total": r["meta"]["count"], "rows": rows}
        print(g, q, r["meta"]["count"])
json.dump(out, open("hits.json", "w"), indent=1, ensure_ascii=False)
