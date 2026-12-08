#!/usr/bin/env python3
"""Enumerate the USGS Store's Vietnam listing and write work/l7014-gates/catalogue.json.

Listing pages (country=VN) give product id, title, scale, date; each 1:50,000 product page gives the series code
(L7014 + sheet number) and the GeoPDF link. One request per second, a browser-style User-Agent, no personal data.
Resumable: product pages already in work/l7014-gates/product-cache/ are not fetched again.

    python3 scripts/l7014_gates/catalogue.py
"""
import json, re, sys, time, html, urllib.request
from pathlib import Path

BASE = "https://store.usgs.gov"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
OUT = Path("work/l7014-gates")
CACHE = OUT / "product-cache"


def get(url):
    time.sleep(1.0)
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
        return r.read().decode("utf-8", "replace")


def listing():
    rows, page = {}, 0
    while True:
        h = get(f"{BASE}/filter-products?keyword=&country=VN&page={page}")
        cards = re.split(r'<div id="matnr-', h)[1:]
        if not cards:
            break
        for c in cards:
            pid = int(re.match(r"(\d+)", c).group(1))
            g = lambda pat: (re.search(pat, c, re.S) or [None, None])[1]
            rows[pid] = {"product": pid, "title": html.unescape((g(r'usa-card__heading[^>]*>(.*?)</h2>') or "").strip()),
                         "scale": (g(r'class="scale">\s*Scale:\s*(.*?)</div>') or "").strip(),
                         "versionDate": (g(r'Version Date:\s*(.*?)</div>') or "").strip()}
        print("listing page", page, len(cards), flush=True)
        page += 1
    return rows


def product(pid):
    f = CACHE / f"{pid}.html"
    if f.exists():
        return f.read_text()
    h = get(f"{BASE}/product/{pid}")
    f.write_text(h)
    return h


def main():
    CACHE.mkdir(parents=True, exist_ok=True)
    rows = listing()
    out = []
    for pid, r in sorted(rows.items()):
        if r["scale"] != "1:50,000":
            continue
        h = product(pid)
        m = re.search(r"<dt[^>]*>Series</dt>\s*<dd>\s*<span class=\"value\">\s*(\S+?)\s*</span>", h)
        code = m.group(1) if m else None
        pdf = re.findall(r'href="(/assets/[^"]*_geo\.pdf)"', h)
        out.append({"sheet": code, "product": pid, "productUrl": f"{BASE}/product/{pid}", "title": r["title"],
                    "versionDate": r["versionDate"], "pdf": BASE + pdf[0] if pdf else None})
    (OUT / "catalogue-all-vn-listing.json").write_text(json.dumps(list(rows.values()), indent=1))
    (OUT / "catalogue.json").write_text(json.dumps(
        {"fetched": time.strftime("%Y-%m-%d"), "source": "store.usgs.gov filter-products country=VN + product pages",
         "n_listing": len(rows), "sheets": out}, indent=1))
    l = [x for x in out if x["sheet"] and x["sheet"].startswith("L7014")]
    print("listing", len(rows), "1:50k", len(out), "L7014", len(l), "with GeoPDF", sum(1 for x in l if x["pdf"]))


if __name__ == "__main__":
    main()
