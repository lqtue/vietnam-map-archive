#!/usr/bin/env python3
"""Compare the measured west shift on series 561 with the one correction a source gives.

Source (read in full, a download of it is NOT committed): Survey of India, Technical Report 1947, Part III, Geodetic
Work, ch. II sec. 4 "French Indo-China Triangulation": the network rests on a rough 1902 longitude at Hanoi Belvedere;
after the 1930/1933 Phu-lien radio-time longitudes "the longitude adopted ... was in error by 34.72 seconds
(centesimal) = 11".25", and later "the F.I.C. values are in terms of a rough value of longitude at Hanoi Belvedere
which needs increasing by 11"."

Usage: python3 origin_shift_561.py   (reads the two OSM score files, writes work/indochine-100k/origin-shift-561.json)
"""
import json, math, random, statistics
from pathlib import Path

D = Path(__file__).resolve().parents[2] / "work/indochine-100k"
CORR_CS = 34.72                     # centesimal seconds, as printed in the report
CORR = CORR_CS * 0.324              # arc-seconds (1 centesimal second = 0.324")
M_PER_ARCSEC_EQ = 6378137 * math.pi / 180 / 3600   # metres per arc-second of longitude at the equator (sphere approx)
PARIS = 2.337229166666667           # code value, indochine100k_georef.py:66
HANOI_GRADE = 114.997608            # Hanoi Belvedere longitude as printed, grades E of Paris

def arcsec(row):
    return row["de"] / (M_PER_ARCSEC_EQ * math.cos(math.radians(row["lat"])))

out = {"corr_arcsec": round(CORR, 2),
       "hanoi_belvedere_lon_greenwich_deg": round(HANOI_GRADE * 0.9 + PARIS, 6),
       "metres_of_corr": {str(l): round(CORR * M_PER_ARCSEC_EQ * math.cos(math.radians(l))) for l in (11, 16, 21)}}
rnd = random.Random(20261204)
for tag, f in (("round1", "osm-check-561-score.json"), ("round2", "osm-check-561-r2-score.json")):
    rows = json.load(open(D / f))["rows"]
    a = [arcsec(r) for r in rows if r.get("de") is not None]
    med = statistics.median(a)
    boots = sorted(statistics.median(rnd.choices(a, k=len(a))) for _ in range(5000))
    out[tag] = {"n": len(a), "median_arcsec_east": round(med, 2),
                "ci95": [round(boots[125], 2), round(boots[4874], 2)],
                "left_after_source_correction_arcsec": round(med + CORR, 2)}
(D / "origin-shift-561.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
