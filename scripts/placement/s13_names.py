#!/usr/bin/env python3
"""S13 name witness: is the catalogue title a place in or near the catalogue cell? Rule: PLAN-100k.md 'S13 name witness'.
Scores the 2nd edition (dev), the 1st edition (fresh) and planted moves. Writes work/indochine-100k/s13-names.json."""
import json, re, sys, unicodedata, contextlib, io
from collections import defaultdict
from pathlib import Path
import numpy as np
from pyproj import Transformer
from shapely.geometry import shape, Point
from scipy.stats import beta
GEO = Path.home() / "Work/Data/geonames"; W = Path("work/indochine-100k"); VW = Path.home() / "Work/Projects/vietnam-map-archive/work/indochine-100k"
PARIS, GRADE = 2.3372291667, 0.9
BONNE = f"+proj=bonne +lat_1=17.1 +lon_0={115 * GRADE + PARIS} +x_0=700000 +y_0=1000000 +ellps=clrk80ign +units=m +no_defs"
fwd = Transformer.from_crs("EPSG:4326", BONNE, always_xy=True)
def norm(s):
    s = re.sub(r"\((W|E|Ouest|Est)\)|\b(Ouest|Est)\b", "", s); s = s.replace("[", "").replace("]", "")
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]", "", s)
idx = defaultdict(list)
for c in ("VN", "LA", "KH", "TH"):
    for line in open(GEO / f"{c}.txt", encoding="utf-8"):
        f = line.rstrip("\n").split("\t"); lat, lon = float(f[4]), float(f[5])
        for n in {f[1], f[2], *f[3].split(",")}:
            k = norm(n)
            if len(k) >= 3: idx[k].append((lon, lat))
up = lambda k, n: float(beta.ppf(.95, k + 1, n - k)) if n else 1.0
def verdict(name, inside):
    pts = idx.get(norm(name))
    if not pts: return None
    return "agree" if any(inside(lon, lat) for lon, lat in pts) else "flag"
def bonne_box(x0, y0, w, h, g=5.0):
    def inside(lon, lat):
        x, y = fwd.transform(lon, lat); x, y = x / 1000, y / 1000
        return x0 - g <= x <= x0 + w + g and y0 - g <= y <= y0 + h + g
    return inside
def score(V, bad):
    got = {n: v for n, v in V.items() if v}
    fl = {n for n, v in got.items() if v == "flag"}; ok = set(got) - bad
    return {"sheets": len(V), "with_verdict": len(got), "misfiled": len(bad), "misfiled_with_verdict": len(bad & set(got)),
            "misfiled_flagged": sorted(bad & fl), "false_flags": len(fl - bad), "of": len(ok),
            "false_share": round(len(fl - bad) / max(1, len(ok)), 3), "false_upper95": round(up(len(fl - bad), len(ok)), 3),
            "false_flag_sheets": sorted(fl - bad)}
# --- 2nd edition (dev) ---
rows = {r["name"]: r for r in json.loads((W / "grid-cells-561.json").read_text())["rows"]}
with contextlib.redirect_stdout(io.StringIO()):
    sys.path.insert(0, "scripts/placement"); import flag3_561 as F3
moved2 = {n for n, why in F3.label.items() if any("MOVED" in w for w in why)} & set(rows)
V2 = {n: verdict(n, bonne_box(r["x_left"], r["y_bottom"], r["width_km"], r["height_km"])) for n, r in rows.items()}
# planted: move the catalogue cell by one column or row
P = []
for n, r in rows.items():
    if n in moved2: continue
    for dx, dy in ((37.5, 0), (-37.5, 0), (0, 50), (0, -50)):
        P.append(verdict(n, bonne_box(r["x_left"] + dx, r["y_bottom"] + dy, r["width_km"], r["height_km"])))
Pv = [p for p in P if p]
# --- 1st edition (fresh) ---
halves = {f["id"]: f for f in json.loads((VW / "grid-325/halves.geojson").read_text())["features"]}
live = json.loads((W / "live-325-2026-12-05.json").read_text())["rows"]
bad1 = {"Kralanh (W)", "Pnom Koulen (E)", "Xieng - Khouang (W)"} | {r["name"] for r in live if norm(r["name"]).startswith("phudien") and r.get("sheet_half") == "W"}
V1 = {}
for r in live:
    h = halves.get(f"325:{r['sheet_number']}:{r['sheet_half']}")
    if not h or not h.get("geometry"): continue
    poly = shape(h["geometry"]).buffer(5 / 111.0)
    V1[r["name"]] = verdict(r["name"], lambda lon, lat, p=poly: p.contains(Point(lon, lat)))
out = {"second_edition_dev": score(V2, moved2), "first_edition_fresh": score(V1, bad1 & set(V1)),
       "first_edition_misfiled_verdicts": {n: V1.get(n, "no catalogue cell") for n in sorted(bad1)},
       "planted_2nd": {"plants": len(P), "with_verdict": len(Pv), "flagged": sum(p == "flag" for p in Pv),
                       "share_of_verdicts": round(sum(p == "flag" for p in Pv) / max(1, len(Pv)), 3)},
       "second_edition_misfiled_verdicts": {n: V2[n] for n in sorted(moved2)}}
f1 = out["first_edition_fresh"]
nb = f1["misfiled_with_verdict"]; ncaught = len(f1["misfiled_flagged"])
out["verdict"] = ("KILL" if f1["false_share"] > .10 or (nb and ncaught == 0) else
                  "pass" if ncaught >= min(3, nb) and f1["false_share"] <= .05 else "fail")
(W / "s13-names.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
print(json.dumps({k: v for k, v in out.items()}, indent=1, ensure_ascii=False))
